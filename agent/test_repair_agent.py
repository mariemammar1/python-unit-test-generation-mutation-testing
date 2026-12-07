import ast
from datetime import date
import re
from typing import Any

from tools.test_generator import _extract_public_symbols, _format_import_instruction
from tools.test_validator import TestValidator

VALID_CLASSIFICATIONS = {
    "incorrect_test",
    "source_defect",
    "ambiguous_behavior",
}
MAX_PYTEST_OUTPUT_CHARS = 3500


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

    def build_repair_prompt(
        self,
        *,
        source_code: str,
        test_code: str,
        pytest_output: str,
        failed_tests: list[str],
        module_name: str,
        previous_error: str | None = None,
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
{feedback}
TASK:
Compare each failing test against the actual source code carefully and classify the root cause:
- `incorrect_test`: the generated test has a wrong expected value, wrong argument order, wrong exception expectation, or non-deterministic date/time assumption, while the source code behaves reasonably according to its implementation.
- `source_defect`: the source code clearly has an unintended bug or violates an explicit specification/invariant.
- `ambiguous_behavior`: you cannot confidently determine the intended behavior from the source code alone.

STRICT RULES:
1. Do NOT blindly weaken assertions or delete failing tests just to make pytest pass.
2. Keep ALL already-passing tests intact and unchanged.
3. Inspect EVERY line and `pytest.raises(...)` block inside the failing test function(s) — not only the first failing line — and verify every call's arguments and expected output/exception against the source code.
4. If `CLASSIFICATION` is `incorrect_test`, you MUST set `CAN_REPAIR: yes` and provide the complete updated pytest file (including ALL imports at the top and all tests) with ONLY the failing test(s) repaired based on the source code logic.
5. When a function uses a default date/time (e.g., `today=None` / `now=None`) and accepts an explicit argument, pass an explicit deterministic date (never `None` unless testing against the real current system date {date.today().isoformat()}) and compute the exact expected result from the source logic.
6. If `CLASSIFICATION` is `source_defect` or `ambiguous_behavior`, set `CAN_REPAIR: no` and leave `REPAIRED_CODE:` empty.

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
    ) -> str:
        symbols = _extract_public_symbols(source_code)
        import_line = _format_import_instruction(module_name, symbols)
        failed_list = ", ".join(failed_tests) if failed_tests else "(collection failure)"
        trimmed_output = pytest_output.strip()[-2000:]
        extra_note = f"\nPrevious validation issue: {previous_error}" if previous_error else ""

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
{trimmed_output}{extra_note}

RULES:
- Start the file with all needed imports, including `import pytest`, `{import_line}`, and any standard-library imports used (e.g. `from datetime import date`).
- Keep all passing tests unchanged.
- Check EVERY assertion and `pytest.raises(...)` block inside each failing test against the source code (including argument order, boundary conditions, and explicit deterministic dates instead of assuming a 2022 date).
- Do not delete failing tests or strip assertions.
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
    ) -> dict[str, Any]:
        """Ask the LLM to diagnose test failures and repair incorrect tests."""
        prompt = self.build_repair_prompt(
            source_code=source_code,
            test_code=test_code,
            pytest_output=pytest_output,
            failed_tests=failed_tests,
            module_name=module_name,
            previous_error=previous_error,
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
            }

        return {
            **parsed,
            "can_repair": True,
            "repaired_code": check["code"],
            "valid": True,
            "validation_error": None,
        }
