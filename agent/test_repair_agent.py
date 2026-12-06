import ast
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
    ) -> str:
        symbols = _extract_public_symbols(source_code)
        import_line = _format_import_instruction(module_name, symbols)

        trimmed_output = pytest_output.strip()
        if len(trimmed_output) > MAX_PYTEST_OUTPUT_CHARS:
            trimmed_output = "...\n" + trimmed_output[-MAX_PYTEST_OUTPUT_CHARS:]

        failed_list = ", ".join(failed_tests) if failed_tests else "(collection or unknown failure)"

        return f"""
You are a senior Python testing engineer diagnosing why generated pytest tests failed.

MODULE: `{module_name}`
REQUIRED IMPORT: `{import_line}`

SOURCE CODE (DO NOT MODIFY THIS):
{source_code}

GENERATED TEST FILE:
{test_code}

FAILED TESTS: {failed_list}

PYTEST FAILURE OUTPUT:
{trimmed_output}

TASK:
Compare each failing test against the actual source code carefully and classify the root cause:
- `incorrect_test`: the generated test has a wrong expected value, wrong setup, wrong exception expectation, or non-deterministic date/time assumption, while the source code behaves reasonably according to its implementation.
- `source_defect`: the source code clearly has an unintended bug or violates an explicit specification/invariant.
- `ambiguous_behavior`: you cannot confidently determine the intended behavior from the source code alone.

STRICT RULES:
1. Do NOT blindly weaken assertions or delete failing tests just to make pytest pass.
2. Keep ALL already-passing tests intact and unchanged whenever possible.
3. Only repair the affected failing test(s) if `CLASSIFICATION` is `incorrect_test`.
4. When a function uses a default date/time (e.g., `today=None` / `now=None`) and accepts an explicit argument, pass a deterministic value and compute the exact expected result from the source logic.
5. If `CLASSIFICATION` is `source_defect` or `ambiguous_behavior`, set `CAN_REPAIR: no` and leave `REPAIRED_CODE:` empty.

Respond using EXACTLY this format:
CLASSIFICATION: <incorrect_test | source_defect | ambiguous_behavior>
CAN_REPAIR: <yes | no>
REASON: <concise one-sentence explanation>
REPAIRED_CODE:
```python
<complete updated pytest file if CAN_REPAIR is yes, otherwise empty>
```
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

    def analyze_and_repair(
        self,
        *,
        source_code: str,
        test_code: str,
        pytest_output: str,
        failed_tests: list[str],
        module_name: str,
    ) -> dict[str, Any]:
        """Ask the LLM to diagnose test failures and propose a safe repair."""
        prompt = self.build_repair_prompt(
            source_code=source_code,
            test_code=test_code,
            pytest_output=pytest_output,
            failed_tests=failed_tests,
            module_name=module_name,
        )
        print(
            f"[TestRepairAgent] Analyzing {len(failed_tests)} failed test(s) "
            f"(module={module_name}, prompt_chars={len(prompt)})"
        )
        raw_response = self.llm_client.generate(prompt)
        parsed = self.parse_response(raw_response)

        if not parsed["can_repair"]:
            return {
                **parsed,
                "valid": False,
                "validation_error": None,
            }

        check = self.validate_repair(
            original_test_code=test_code,
            repaired_code=parsed["repaired_code"],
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
            "repaired_code": check["code"],
            "valid": True,
            "validation_error": None,
        }
