import ast
from datetime import date


def _extract_public_symbols(source_code: str) -> list[str]:
    """Extract top-level function and class names defined in Python source."""
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []

    symbols: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if not node.name.startswith("_"):
                symbols.append(node.name)
    return symbols


def _format_import_instruction(module_name: str, symbols: list[str]) -> str:
    if symbols:
        return f"from {module_name} import {', '.join(symbols)}"
    return f"import {module_name}"


MAX_MUTANTS_IN_PROMPT = 3
MAX_SNIPPET_CHARS = 120


def _truncate_snippet(text: str, limit: int = MAX_SNIPPET_CHARS) -> str:
    cleaned = " ".join(text.strip().splitlines())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3] + "..."


class TestGenerator:
    def __init__(self, llm_client):
        self.llm_client = llm_client

    def build_initial_prompt(
        self,
        source_code: str,
        module_name: str = "subject.calculator",
        symbol_names: list[str] | None = None,
    ) -> str:
        symbols = (
            symbol_names
            if symbol_names is not None
            else _extract_public_symbols(source_code)
        )
        import_line = _format_import_instruction(module_name, symbols)
        symbols_desc = (
            ", ".join(symbols)
            if symbols
            else f"the public definitions in {module_name}"
        )

        return f"""
        You are a Python software testing expert.

        Analyze the source code carefully before generating tests.
        Current system date: {date.today().isoformat()}

        Your task is to generate a complete pytest test file that verifies
        the actual behavior of {symbols_desc} in module `{module_name}`.

        Rules:
        - Generate tests only for functions, methods, and classes present in the source code.
        - Write small, independent `test_*` functions (one scenario or edge case per function) rather than packing many unrelated assertions into one large function.
        - Do NOT create multiple redundant `test_*_edge_cases` / `test_*_empty_*` functions testing the same validation error repeatedly; keep one focused test per distinct branch or exception case.
        - When the source code raises an exception (e.g., `raise ValueError(...)`), ALWAYS test it using `with pytest.raises(ExceptionType):` — NEVER compare return values against strings like `"ValueError: ..."` or error messages.
        - Import from `{module_name}` using this exact import:
        {import_line}
        - Use pytest when needed.
        - Test normal behavior, boundary cases, and edge cases.
        - Test valid inputs, invalid inputs (e.g., ValueError/TypeError) ONLY when the source code explicitly raises them, and relevant data types.
        - Calculate expected results by carefully tracing the exact logic in the source code step by step.
        - Never assume an outdated "current" date or year; when a function or method accepts an optional reference date/time parameter (such as `today=None` or `now=None`), ALWAYS pass an explicit deterministic value in tests.
        - Never invent exceptions, parameters, constants, or unsupported behaviors that do not exist in the source code.
        - For floating-point results, use pytest.approx().
        - If you use pytest.approx() or pytest.raises(), you MUST include "import pytest" at the beginning of the generated test file.
        - Always include every required standard library or third-party import used in the generated tests (e.g., `from datetime import date` if testing dates).
        - Do not redefine the tested functions or classes.
        - Do not modify the source code.
        - Do not include explanations or Markdown code fences.
        - Return only executable Python code.

        Source code:
        {source_code}
        """

    def build_improvement_prompt(
        self,
        source_code: str,
        improvement_instructions: list[dict],
        module_name: str = "subject.calculator",
        symbol_names: list[str] | None = None,
        max_mutants: int = MAX_MUTANTS_IN_PROMPT,
        existing_test_names: list[str] | None = None,
        existing_tests_code: str | None = None,
        strategy_mode: str | None = None,
        previous_feedback: str | None = None,
    ) -> str:
        symbols = (
            symbol_names
            if symbol_names is not None
            else _extract_public_symbols(source_code)
        )
        import_line = _format_import_instruction(module_name, symbols)

        selected = improvement_instructions[:max_mutants]
        lines = []
        for instruction in selected:
            location = instruction.get("location")
            loc_suffix = f" ({location})" if location else ""
            entry = (
                f"- {instruction.get('mutant_id', 'unknown')}"
                f"{loc_suffix} "
                f"[{instruction.get('strategy', 'general_test')}]: "
                f"{instruction.get('instruction', '')}"
            )
            original = instruction.get("original")
            mutated = instruction.get("mutated")
            if original or mutated:
                entry += (
                    f"\n  original: {_truncate_snippet(original or '')}"
                    f"\n  mutated:  {_truncate_snippet(mutated or '')}"
                )
            lines.append(entry)

        remaining = len(improvement_instructions) - len(selected)
        if remaining > 0:
            lines.append(f"- ... and {remaining} more surviving mutants.")

        instructions_text = "\n".join(lines)
        strategy_block = f"\nSTRATEGY FOCUS: {strategy_mode}\n" if strategy_mode else ""
        feedback_block = (
            f"\nPREVIOUS ITERATION FEEDBACK:\n{previous_feedback}\n"
            if previous_feedback
            else ""
        )
        existing_block = (
            "\nEXISTING TEST NAMES (use different unique names, do not repeat them):\n"
            + ", ".join(existing_test_names)
            + "\n"
            if existing_test_names
            else ""
        )
        existing_excerpt_block = ""
        if existing_tests_code:
            compact_tests = existing_tests_code.strip()
            if len(compact_tests) > 1200:
                compact_tests = compact_tests[:1200] + "\n# ..."
            existing_excerpt_block = f"\nEXISTING TESTS SUMMARY (avoid repeating the same inputs/assertions):\n{compact_tests}\n"

        return f"""
You are a Python pytest engineer. Write ONLY new, concise pytest test functions
to kill the surviving mutants in `{module_name}` while verifying original behavior.

SOURCE CODE:
{source_code}
{strategy_block}{feedback_block}{existing_block}{existing_excerpt_block}
SURVIVING MUTANTS:
{instructions_text}

REASONING APPROACH PER MUTANT:
1. Identify the exact statement change (`original` vs `mutated`).
2. Choose concrete inputs where original behavior differs from the mutated behavior.
3. Write a small focused `test_*` function whose assertion fails on the mutant and passes on the source code.

RULES:
- Import from `{module_name}` using: {import_line}
- Add `import pytest` if using `pytest.approx()` or `pytest.raises()`.
- Assert ONLY the true behavior of the source code; choose inputs (especially exact boundaries) that distinguish original from mutated code.
- Write at most 1 concise `test_*` function per listed mutant using NEW unique names so tests can be appended cleanly without overwriting existing tests.
- Do not redefine source functions/classes, and do not include explanations or Markdown fences.
- Return only executable Python code.
"""

    def generate_initial_tests(
        self,
        source_code: str,
        module_name: str = "subject.calculator",
        symbol_names: list[str] | None = None,
    ) -> str:
        prompt = self.build_initial_prompt(
            source_code,
            module_name=module_name,
            symbol_names=symbol_names,
        )
        print(
            f"[TestGenerator] Initial prompt built "
            f"(module={module_name}, source_chars={len(source_code)}, "
            f"prompt_chars={len(prompt)})"
        )
        return self.llm_client.generate(prompt)

    def generate_improved_tests(
        self,
        source_code: str,
        improvement_instructions: list[dict],
        module_name: str = "subject.calculator",
        symbol_names: list[str] | None = None,
        existing_test_names: list[str] | None = None,
        existing_tests_code: str | None = None,
        strategy_mode: str | None = None,
        previous_feedback: str | None = None,
    ) -> str:
        prompt = self.build_improvement_prompt(
            source_code,
            improvement_instructions,
            module_name=module_name,
            symbol_names=symbol_names,
            existing_test_names=existing_test_names,
            existing_tests_code=existing_tests_code,
            strategy_mode=strategy_mode,
            previous_feedback=previous_feedback,
        )
        included = min(len(improvement_instructions), MAX_MUTANTS_IN_PROMPT)
        print(
            f"[TestGenerator] Improvement prompt built "
            f"(module={module_name}, source_chars={len(source_code)}, "
            f"mutants_total={len(improvement_instructions)}, "
            f"mutants_in_prompt={included}, prompt_chars={len(prompt)})"
        )
        return self.llm_client.generate(prompt)

    def repair_syntax_errors(
        self,
        broken_code: str,
        source_code: str,
        validation_error: str,
        *,
        module_name: str = "subject.calculator",
        symbol_names: list[str] | None = None,
    ) -> str:
        symbols = (
            symbol_names
            if symbol_names is not None
            else _extract_public_symbols(source_code)
        )
        import_line = _format_import_instruction(module_name, symbols)
        prompt = f"""
Fix the Python syntax or import error in this generated pytest file for module `{module_name}`.

VALIDATION ERROR:
{validation_error}

SOURCE CODE:
{source_code}

BROKEN TEST CODE:
{broken_code}

RULES:
- Fix ONLY the syntax/import/undefined-name issues and complete any truncated function cleanly.
- Include `import pytest` and `{import_line}`.
- Do not copy or redefine any source function or class. Top-level function definitions must be pytest tests whose names start with `test_`.
- If a helper name is undefined, import the existing helper; do not reimplement it in the test file.
- Preserve all intended assertions and test functions without weakening them.
- Return ONLY pure executable Python code (no explanations, no Markdown fences).
"""
        print(
            f"[TestGenerator] Syntax repair prompt built "
            f"(module={module_name}, error={validation_error})"
        )
        return self.llm_client.generate(prompt)
