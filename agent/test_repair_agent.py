import ast
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

from tools.test_generator import _extract_public_symbols, _format_import_instruction
from tools.test_validator import TestValidator

VALID_CLASSIFICATIONS = {
    "incorrect_test",
    "source_defect",
    "ambiguous_behavior",
}
MAX_PYTEST_OUTPUT_CHARS = 6000


def extract_test_function_names(test_code: str) -> list[str]:
    """Return top-level pytest function names from Python test source."""
    try:
        tree = ast.parse(test_code)
    except SyntaxError:
        return []

    return [
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    ]


def _has_assertions(test_code: str) -> bool:
    """Ensure the test file contains at least one assert or pytest.raises check."""
    try:
        tree = ast.parse(test_code)
    except SyntaxError:
        return False

    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Attribute) and node.attr == "raises":
            return True
    return False


def _slice_node_source(source: str, node: ast.AST) -> str:
    lines = source.splitlines()
    start = getattr(node, "lineno", 1) - 1
    end = getattr(node, "end_lineno", start + 1)
    return "\n".join(lines[start:end])


def _merge_repaired_tests(
    original_test_code: str,
    candidate_code: str,
    failed_tests: list[str],
) -> str:
    """Merge repaired failing test functions and imports into the original test file.

    Preserves all existing imports and passing test functions verbatim while
    replacing only the failing test function definitions present in candidate_code.
    """
    try:
        orig_tree = ast.parse(original_test_code)
        cand_tree = ast.parse(candidate_code)
    except SyntaxError:
        return candidate_code

    failed_base_names = {name.split("[", 1)[0] for name in failed_tests}

    orig_imports: set[str] = set()
    for node in orig_tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            orig_imports.add(_slice_node_source(original_test_code, node).strip())

    extra_imports: list[str] = []
    repaired_funcs: dict[str, str] = {}
    for node in cand_tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imp_src = _slice_node_source(candidate_code, node).strip()
            if imp_src and imp_src not in orig_imports:
                orig_imports.add(imp_src)
                extra_imports.append(imp_src)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            repaired_funcs[node.name] = _slice_node_source(candidate_code, node)

    if not failed_base_names:
        # Collection failure or no named test functions: keep candidate if it has imports
        if extra_imports or orig_imports:
            return candidate_code
        return candidate_code

    # Only splice functions that were actually failing (preserve passing tests verbatim)
    if not any(name in repaired_funcs for name in failed_base_names):
        return candidate_code

    rebuilt_parts: list[str] = []
    inserted_extra_imports = False

    for node in orig_tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            rebuilt_parts.append(_slice_node_source(original_test_code, node))
        else:
            if extra_imports and not inserted_extra_imports:
                rebuilt_parts.extend(extra_imports)
                inserted_extra_imports = True
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in failed_base_names and node.name in repaired_funcs:
                rebuilt_parts.append(repaired_funcs[node.name])
            else:
                rebuilt_parts.append(_slice_node_source(original_test_code, node))

    if extra_imports and not inserted_extra_imports:
        rebuilt_parts = extra_imports + rebuilt_parts

    return "\n\n".join(part.strip("\n") for part in rebuilt_parts if part.strip()) + "\n"


class TestRepairAgent:
    """Analyzes failed generated pytest tests and repairs incorrect test code."""

    __test__ = False

    def __init__(self, llm_client, validator: TestValidator | None = None):
        self.llm_client = llm_client
        self.validator = validator or TestValidator()

    def _observe_failing_test_statements(
        self,
        *,
        test_code: str,
        failed_tests: list[str],
        project_dir: str | Path | None,
    ) -> str:
        """Observe actual return values/exceptions of statements inside failing tests without modifying source."""
        if not project_dir or not failed_tests:
            return ""
        project_path = Path(project_dir)
        if not project_path.is_dir():
            return ""

        failed_base_names = sorted({name.split("[", 1)[0] for name in failed_tests if name})
        if not failed_base_names:
            return ""

        probe_script = r'''
import ast, contextlib, io, json, re, sys

payload = json.loads(sys.stdin.read())
test_code = payload["test_code"]
target_names = set(payload["failed_names"])

try:
    tree = ast.parse(test_code)
except SyntaxError:
    print("")
    sys.exit(0)

base_ns = {}
for node in tree.body:
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        try:
            exec(compile(ast.Module(body=[node], type_ignores=[]), "<test_imports>", "exec"), base_ns)
        except Exception:
            pass

observations = []
for node in tree.body:
    if not isinstance(node, ast.FunctionDef) or node.name not in target_names:
        continue
    if node.args.args:
        continue
    local_ns = dict(base_ns)
    func_mismatches = 0
    for stmt in node.body:
        if len(observations) >= 30 or func_mismatches >= 6:
            break
        stmt_src = (ast.get_source_segment(test_code, stmt) or "").strip()
        lineno = getattr(stmt, "lineno", "?")
        if isinstance(stmt, ast.Assert):
            test_expr = stmt.test
            if isinstance(test_expr, ast.Compare) and len(test_expr.comparators) == 1:
                lhs_src = ast.get_source_segment(test_code, test_expr.left) or "expr"
                rhs_src = ast.get_source_segment(test_code, test_expr.comparators[0]) or "expected"
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        actual_val = eval(compile(ast.Expression(body=test_expr.left), "<probe_lhs>", "eval"), local_ns)
                except Exception as exc:
                    observations.append(
                        f"- MISMATCH [RAISED EXCEPTION] in `{node.name}` line {lineno}: `{lhs_src}` raised {type(exc).__name__}({str(exc)!r}) instead of returning `{rhs_src}` -> REPLACE WITH:\n"
                        f"    with pytest.raises({type(exc).__name__}):\n        {lhs_src}"
                    )
                    func_mismatches += 1
                    continue

                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        expected_val = eval(compile(ast.Expression(body=test_expr.comparators[0]), "<probe_rhs>", "eval"), local_ns)
                    op = test_expr.ops[0]
                    passed = False
                    if isinstance(op, ast.Eq):
                        passed = actual_val == expected_val
                    elif isinstance(op, ast.NotEq):
                        passed = actual_val != expected_val
                    elif isinstance(op, ast.Is):
                        passed = actual_val is expected_val
                    elif isinstance(op, ast.IsNot):
                        passed = actual_val is not expected_val
                    elif isinstance(op, ast.In):
                        passed = actual_val in expected_val
                    elif isinstance(op, ast.NotIn):
                        passed = actual_val not in expected_val
                    elif isinstance(op, ast.Lt):
                        passed = actual_val < expected_val
                    elif isinstance(op, ast.LtE):
                        passed = actual_val <= expected_val
                    elif isinstance(op, ast.Gt):
                        passed = actual_val > expected_val
                    elif isinstance(op, ast.GtE):
                        passed = actual_val >= expected_val
                    else:
                        passed = bool(eval(compile(ast.Expression(body=test_expr), "<probe_cmp>", "eval"), local_ns))
                    if not passed:
                        op_src = ast.get_source_segment(test_code, op) or "=="
                        suggested = f"assert {lhs_src} is {actual_val!r}" if isinstance(op, (ast.Is, ast.IsNot)) else f"assert {lhs_src} == {actual_val!r}"
                        observations.append(
                            f"- MISMATCH [WRONG EXPECTED VALUE] in `{node.name}` line {lineno}: `{lhs_src}` returned {actual_val!r} (NOT {expected_val!r}) -> REPLACE `{stmt_src}` WITH: `{suggested}`"
                        )
                        func_mismatches += 1
                except Exception:
                    observations.append(
                        f"- MISMATCH [WRONG EXPECTED VALUE] in `{node.name}` line {lineno}: `{lhs_src}` returned {actual_val!r} (test expected `{rhs_src}`) -> REPLACE `{stmt_src}` WITH: `assert {lhs_src} == {actual_val!r}`"
                    )
                    func_mismatches += 1
            else:
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        ok = eval(compile(ast.Expression(body=test_expr), "<probe>", "eval"), local_ns)
                    if not ok:
                        observations.append(f"- MISMATCH [ASSERTION FALSE] in `{node.name}` line {lineno}: `{stmt_src}`")
                        func_mismatches += 1
                except Exception as exc:
                    observations.append(
                        f"- MISMATCH [RAISED EXCEPTION] in `{node.name}` line {lineno}: `{stmt_src}` raised {type(exc).__name__}({str(exc)!r})"
                    )
                    func_mismatches += 1
        elif isinstance(stmt, ast.With):
            raises_item = None
            for item in stmt.items:
                ctx_src = ast.get_source_segment(test_code, item.context_expr) or ""
                if "raises" in ctx_src:
                    raises_item = item.context_expr
                    break
            if raises_item is not None:
                expected_exc_type = Exception
                match_pattern = None
                if isinstance(raises_item, ast.Call):
                    if raises_item.args:
                        try:
                            expected_exc_type = eval(compile(ast.Expression(body=raises_item.args[0]), "<probe_exc>", "eval"), local_ns)
                        except Exception:
                            expected_exc_type = Exception
                    for kw in raises_item.keywords:
                        if kw.arg == "match":
                            try:
                                match_pattern = eval(compile(ast.Expression(body=kw.value), "<probe_match>", "eval"), local_ns)
                            except Exception:
                                pass
                inner_src = "\n".join((ast.get_source_segment(test_code, s) or "") for s in stmt.body).strip()
                try:
                    res_val = None
                    with contextlib.redirect_stdout(io.StringIO()):
                        if len(stmt.body) == 1 and isinstance(stmt.body[0], ast.Expr):
                            res_val = eval(compile(ast.Expression(body=stmt.body[0].value), "<probe_with_eval>", "eval"), local_ns)
                        else:
                            exec(compile(ast.Module(body=stmt.body, type_ignores=[]), "<probe_with>", "exec"), local_ns)
                    observations.append(
                        f"- MISMATCH [DID NOT RAISE] in `{node.name}` line {lineno}: `{inner_src}` returned {res_val!r} cleanly (did NOT raise) -> REMOVE the `with pytest.raises(...)` block completely and use `assert {inner_src} == {res_val!r}` (if not already present; never keep both `assert` and `pytest.raises` for the same call)"
                    )
                    func_mismatches += 1
                except Exception as exc:
                    if not isinstance(exc, expected_exc_type):
                        observations.append(
                            f"- MISMATCH [WRONG EXCEPTION TYPE] in `{node.name}` line {lineno}: `{inner_src}` raised {type(exc).__name__}({str(exc)!r}), expected {getattr(expected_exc_type, '__name__', expected_exc_type)}"
                        )
                        func_mismatches += 1
                    elif match_pattern is not None and not re.search(str(match_pattern), str(exc)):
                        observations.append(
                            f"- MISMATCH [WRONG EXCEPTION MESSAGE] in `{node.name}` line {lineno}: `{inner_src}` raised {type(exc).__name__}({str(exc)!r}), did not match {match_pattern!r}"
                        )
                        func_mismatches += 1
        else:
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec(compile(ast.Module(body=[stmt], type_ignores=[]), "<probe_stmt>", "exec"), local_ns)
            except Exception as exc:
                observations.append(
                    f"- MISMATCH [STATEMENT ERROR] in `{node.name}` line {lineno}: `{stmt_src}` raised {type(exc).__name__}({str(exc)!r})"
                )
                func_mismatches += 1

print("\n".join(observations))
'''
        env = os.environ.copy()
        extra_paths = []
        src_dir = project_path / "src"
        if src_dir.is_dir():
            extra_paths.append(str(src_dir))
        extra_paths.append(str(project_path))
        if env.get("PYTHONPATH"):
            extra_paths.append(env["PYTHONPATH"])
        env["PYTHONPATH"] = os.pathsep.join(extra_paths)

        try:
            proc = subprocess.run(
                [sys.executable, "-c", probe_script],
                input=json.dumps({"test_code": test_code, "failed_names": failed_base_names}),
                cwd=str(project_path),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
            if proc.returncode == 0:
                return (proc.stdout or "").strip()
        except (subprocess.TimeoutExpired, OSError):
            return ""
        return ""

    def build_repair_prompt(
        self,
        *,
        source_code: str,
        test_code: str,
        pytest_output: str,
        failed_tests: list[str],
        module_name: str,
        previous_error: str | None = None,
        observed_behavior: str = "",
    ) -> str:
        symbols = _extract_public_symbols(source_code)
        import_line = _format_import_instruction(module_name, symbols)

        trimmed_output = pytest_output.strip()
        if len(trimmed_output) > MAX_PYTEST_OUTPUT_CHARS:
            trimmed_output = "...\n" + trimmed_output[-MAX_PYTEST_OUTPUT_CHARS:]

        failed_list = ", ".join(failed_tests) if failed_tests else "(collection or unknown failure)"
        feedback = (
            f"\nPREVIOUS REPAIR ATTEMPT ISSUE (fix this too):\n{previous_error}\n"
            if previous_error
            else ""
        )
        observed_block = (
            f"\nACTUAL OBSERVED BEHAVIOR OF STATEMENTS IN FAILING TEST(S):\n{observed_behavior}\n"
            if observed_behavior
            else ""
        )

        return f"""
You are a senior Python testing engineer diagnosing why generated pytest tests failed.

MODULE: `{module_name}`
REQUIRED IMPORT: `{import_line}`
CURRENT SYSTEM DATE: {date.today().isoformat()}

SOURCE CODE (DO NOT MODIFY THIS):
{source_code}

GENERATED TEST FILE:
{test_code}

FAILED TESTS: {failed_list}

PYTEST FAILURE OUTPUT:
{trimmed_output}
{observed_block}{feedback}
TASK:
Compare each failing test against the actual source code carefully and classify the root cause:
- `incorrect_test`: the generated test has a wrong expected value, wrong argument order, wrong exception expectation, or non-deterministic date/time assumption, while the source code behaves reasonably according to its implementation.
- `source_defect`: the source code clearly has an unintended bug or violates an explicit specification/invariant.
- `ambiguous_behavior`: you cannot confidently determine the intended behavior from the source code alone.

STRICT RULES:
1. Do NOT blindly weaken assertions or delete failing tests just to make pytest pass.
2. Keep ALL already-passing tests intact and unchanged.
3. Inspect EVERY line and `pytest.raises(...)` block across ALL failing test functions listed in FAILED TESTS — fix ALL failing functions together, not just the first one.
4. When `CLASSIFICATION` is `incorrect_test` and `ACTUAL OBSERVED BEHAVIOR` gives exact `-> REPLACE ... WITH: ...` assertions computed from the real source code, copy those exact verified assertions (do NOT alter or invent different expected values or guess string characters).
5. NEVER compare a return value to an exception string (e.g., `assert fn(...) == "ValueError: ..."`): whenever `[RAISED EXCEPTION]` is observed and the source code raises that exception, rewrite the check using `with pytest.raises(ExceptionType):`.
6. Whenever `[DID NOT RAISE]` is observed because the source code returns a value for that input, completely REMOVE that `with pytest.raises(...)` block and replace it with an `assert` on the actual return value (never leave both `assert` and `with pytest.raises(...)` for the same input).
7. Do NOT invent business logic or add duplicate redundant edge-case functions during repair.
8. If `CLASSIFICATION` is `incorrect_test`, you MUST set `CAN_REPAIR: yes` and provide the complete updated pytest file (including ALL imports at the top and all tests) with ONLY the failing test(s) repaired based on the source code logic and observed behavior.
9. When a function uses a default date/time (e.g., `today=None` / `now=None`) and accepts an explicit argument, pass an explicit deterministic date (never `None` unless testing against the real current system date {date.today().isoformat()}) and compute the exact expected result from the source logic.
10. If `CLASSIFICATION` is `source_defect` or `ambiguous_behavior`, set `CAN_REPAIR: no` and leave `REPAIRED_CODE:` empty.

Respond using EXACTLY this format:
CLASSIFICATION: <incorrect_test | source_defect | ambiguous_behavior>
CAN_REPAIR: <yes | no>
REASON: <concise one-sentence explanation>
REPAIRED_CODE:
```python
<complete updated pytest file if CLASSIFICATION is incorrect_test, otherwise empty>
```
"""

    def build_targeted_fix_prompt(
        self,
        *,
        source_code: str,
        test_code: str,
        pytest_output: str,
        failed_tests: list[str],
        module_name: str,
        diagnosis_reason: str,
        previous_error: str | None = None,
        observed_behavior: str = "",
    ) -> str:
        symbols = _extract_public_symbols(source_code)
        import_line = _format_import_instruction(module_name, symbols)
        failed_list = ", ".join(failed_tests) if failed_tests else "(collection failure)"
        trimmed_output = pytest_output.strip()[-2000:]
        extra_note = f"\nPrevious validation issue: {previous_error}" if previous_error else ""
        observed_block = (
            f"\nACTUAL OBSERVED BEHAVIOR OF STATEMENTS IN FAILING TEST(S):\n{observed_behavior}\n"
            if observed_behavior
            else ""
        )

        return f"""
You diagnosed the pytest failure as `incorrect_test`: {diagnosis_reason}
Now write the COMPLETE, executable repaired pytest file for `{module_name}`.
CURRENT SYSTEM DATE: {date.today().isoformat()}

SOURCE CODE (DO NOT MODIFY):
{source_code}

CURRENT TEST FILE:
{test_code}

FAILED TESTS TO FIX: {failed_list}
FAILURE TRACEBACK:
{trimmed_output}{observed_block}{extra_note}

RULES:
- Start the file with all needed imports, including `import pytest`, `{import_line}`, and any standard-library imports used (e.g. `from datetime import date`).
- Keep all passing tests unchanged and fix ALL failing functions listed in FAILED TESTS TO FIX.
- Compare EVERY assertion and `pytest.raises(...)` block against the source code and observed behavior above; copy exact verified `REPLACE ... WITH:` assertions from `ACTUAL OBSERVED BEHAVIOR` without guessing values.
- When the source raises an exception (`[RAISED EXCEPTION]`), ALWAYS use `with pytest.raises(ExceptionType):` rather than comparing against an error string.
- When `[DID NOT RAISE]` is observed and matches the source logic, replace `pytest.raises(...)` with an exact assertion on the returned value.
- Do not delete failing tests, strip assertions, or add extra redundant edge-case tests.
- Return ONLY executable Python code (no explanations, no Markdown prose).
"""

    def parse_response(self, raw_response: str) -> dict[str, Any]:
        """Parse structured classification, repair decision, reason, and code."""
        text = (raw_response or "").strip()

        cls_match = re.search(
            r"^\s*CLASSIFICATION:\s*([a-zA-Z_]+)",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        classification = cls_match.group(1).lower() if cls_match else "ambiguous_behavior"
        if classification not in VALID_CLASSIFICATIONS:
            classification = "ambiguous_behavior"

        can_match = re.search(
            r"^\s*CAN_REPAIR:\s*(yes|no|true|false)",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        can_repair = False
        if can_match:
            can_repair = can_match.group(1).lower() in ("yes", "true")

        reason_match = re.search(
            r"^\s*REASON:\s*(.+)$",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        reason = reason_match.group(1).strip() if reason_match else "No diagnosis provided."

        code_section_match = re.search(
            r"REPAIRED_CODE:\s*(.*)$",
            text,
            re.DOTALL | re.IGNORECASE,
        )
        raw_code = code_section_match.group(1).strip() if code_section_match else ""
        cleaned_code = self.validator.clean_generated_code(raw_code) if raw_code else ""

        if classification != "incorrect_test":
            can_repair = False
        elif cleaned_code:
            # Classification is incorrect_test with repaired code -> eligible for repair
            can_repair = True

        return {
            "classification": classification,
            "can_repair": can_repair and bool(cleaned_code),
            "reason": reason,
            "repaired_code": cleaned_code,
        }

    def validate_repair(
        self,
        *,
        original_test_code: str,
        repaired_code: str,
        failed_tests: list[str],
    ) -> dict[str, Any]:
        """Verify repaired test code is valid and preserves previously passing tests."""
        validation = self.validator.validate(repaired_code)
        if not validation["valid"]:
            return {
                "valid": False,
                "code": validation["code"],
                "error": f"Repaired test failed validation: {validation['error']}",
            }

        validated_code = validation["code"]
        if not _has_assertions(validated_code):
            return {
                "valid": False,
                "code": validated_code,
                "error": "Repaired test file contains no assertions.",
            }

        failed_base_names = {name.split("[", 1)[0] for name in failed_tests}
        original_names = extract_test_function_names(original_test_code)
        repaired_names = set(extract_test_function_names(validated_code))

        passing_names = [name for name in original_names if name not in failed_base_names]
        missing_passing = [name for name in passing_names if name not in repaired_names]
        if missing_passing:
            return {
                "valid": False,
                "code": validated_code,
                "error": (
                    "Repaired test file dropped previously passing test(s): "
                    + ", ".join(missing_passing)
                ),
            }

        return {
            "valid": True,
            "code": validated_code,
            "error": None,
        }

    def _prepare_and_validate(
        self,
        *,
        original_test_code: str,
        candidate_code: str,
        failed_tests: list[str],
    ) -> dict[str, Any]:
        merged = _merge_repaired_tests(
            original_test_code=original_test_code,
            candidate_code=candidate_code,
            failed_tests=failed_tests,
        )
        return self.validate_repair(
            original_test_code=original_test_code,
            repaired_code=merged,
            failed_tests=failed_tests,
        )

    def analyze_and_repair(
        self,
        *,
        source_code: str,
        test_code: str,
        pytest_output: str,
        failed_tests: list[str],
        module_name: str,
        previous_error: str | None = None,
        project_dir: str | Path | None = None,
    ) -> dict[str, Any]:
        """Ask the LLM to diagnose test failures and repair incorrect tests."""
        observed_behavior = self._observe_failing_test_statements(
            test_code=test_code,
            failed_tests=failed_tests,
            project_dir=project_dir,
        )
        prompt = self.build_repair_prompt(
            source_code=source_code,
            test_code=test_code,
            pytest_output=pytest_output,
            failed_tests=failed_tests,
            module_name=module_name,
            previous_error=previous_error,
            observed_behavior=observed_behavior,
        )
        print(
            f"[TestRepairAgent] Analyzing {len(failed_tests)} failed test(s) "
            f"(module={module_name}, prompt_chars={len(prompt)})"
        )
        raw_response = self.llm_client.generate(prompt)
        parsed = self.parse_response(raw_response)

        if parsed["classification"] != "incorrect_test":
            return {
                **parsed,
                "can_repair": False,
                "valid": False,
                "validation_error": None,
                "observed_behavior": observed_behavior,
            }

        # Try validating the parsed repair (merging imports & passing tests safely)
        check = None
        if parsed["repaired_code"]:
            check = self._prepare_and_validate(
                original_test_code=test_code,
                candidate_code=parsed["repaired_code"],
                failed_tests=failed_tests,
            )

        # If classification is incorrect_test but code was missing or invalid,
        # invoke a focused follow-up repair generation call.
        if check is None or not check["valid"]:
            val_err = check["error"] if check else "No repaired code returned in diagnosis."
            print(f"[TestRepairAgent] Triggering focused repair generation ({val_err})")
            fix_prompt = self.build_targeted_fix_prompt(
                source_code=source_code,
                test_code=test_code,
                pytest_output=pytest_output,
                failed_tests=failed_tests,
                module_name=module_name,
                diagnosis_reason=parsed["reason"],
                previous_error=val_err,
                observed_behavior=observed_behavior,
            )
            raw_fix = self.llm_client.generate(fix_prompt)
            cleaned_fix = self.validator.clean_generated_code(raw_fix)
            check = self._prepare_and_validate(
                original_test_code=test_code,
                candidate_code=cleaned_fix,
                failed_tests=failed_tests,
            )

        if not check["valid"]:
            return {
                **parsed,
                "can_repair": False,
                "valid": False,
                "validation_error": check["error"],
                "observed_behavior": observed_behavior,
            }

        return {
            **parsed,
            "can_repair": True,
            "repaired_code": check["code"],
            "valid": True,
            "validation_error": None,
            "observed_behavior": observed_behavior,
        }
