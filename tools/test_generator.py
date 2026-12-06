import ast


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


MAX_MUTANTS_IN_PROMPT = 6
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

        Your task is to generate a complete pytest test file that verifies
        the actual behavior of {symbols_desc} in module `{module_name}`.

        Rules:
        - Generate tests only for functions, methods, and classes present in the source code.
        - Import from `{module_name}` using this exact import:
        {import_line}
        - Use pytest when needed.
        - Test normal behavior, boundary cases, and edge cases.
        - Test valid inputs, invalid inputs (e.g., ValueError/TypeError) ONLY when the source code explicitly raises them, and relevant data types.
        - Calculate expected results by carefully tracing the exact logic in the source code step by step.
        - Never assume a fixed "current" date, year, or wall-clock time; when a function or method accepts an optional reference date/time parameter (such as `today=None` or `now=None`), ALWAYS pass an explicit deterministic value in tests.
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
            entry = (
                f"- {instruction.get('mutant_id', 'unknown')} "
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

        return f"""
You are a Python pytest engineer. Write ONLY new, concise pytest test functions
to kill the surviving mutants in `{module_name}` while verifying original behavior.

SOURCE CODE:
{source_code}

SURVIVING MUTANTS:
{instructions_text}

RULES:
- Import from `{module_name}` using: {import_line}
- Add `import pytest` if using `pytest.approx()` or `pytest.raises()`.
- Assert ONLY the true behavior of the source code; choose inputs (especially exact boundaries) that distinguish original from mutated code.
- Use unique `test_*` function names so new tests can be appended cleanly.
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
    ) -> str:
        prompt = self.build_improvement_prompt(
            source_code,
            improvement_instructions,
            module_name=module_name,
            symbol_names=symbol_names,
        )
        included = min(len(improvement_instructions), MAX_MUTANTS_IN_PROMPT)
        print(
            f"[TestGenerator] Improvement prompt built "
            f"(module={module_name}, source_chars={len(source_code)}, "
            f"mutants_total={len(improvement_instructions)}, "
            f"mutants_in_prompt={included}, prompt_chars={len(prompt)})"
        )
        return self.llm_client.generate(prompt)
