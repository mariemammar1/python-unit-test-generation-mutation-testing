
import ast
import re
import subprocess
import sys
import textwrap


_PYTHON_START_PATTERN = re.compile(
    r"^(?:import\s+\w|from\s+\w|def\s+\w|async\s+def\s+\w|class\s+\w|@|#\s|\"\"\"|'''|[A-Za-z_]\w*\s*=)"
)


class TestValidator:
    __test__ = False

    @staticmethod
    def _is_parseable(code: str) -> bool:
        if not code.strip():
            return False
        try:
            ast.parse(code)
            return True
        except SyntaxError:
            return False

    @staticmethod
    def _extract_fenced_blocks(text: str) -> str | None:
        """Extract Python code from closed or unclosed Markdown fences."""
        closed_matches = list(
            re.finditer(
                r"```([A-Za-z0-9_-]*)[ \t]*\r?\n(.*?)```",
                text,
                re.DOTALL,
            )
        )
        if closed_matches:
            python_blocks = [
                textwrap.dedent(m.group(2)).strip()
                for m in closed_matches
                if m.group(1).lower() in ("", "python", "python3", "py")
            ]
            chosen = python_blocks or [
                textwrap.dedent(m.group(2)).strip() for m in closed_matches
            ]
            combined = "\n\n".join(block for block in chosen if block)
            return combined.strip() if combined else None

        # Handle truncated / unclosed opening fence (e.g. "Here are tests:\n```python\n...")
        unclosed = re.search(
            r"```(?:python3?|py)?[ \t]*\r?\n(.*)$",
            text,
            re.DOTALL | re.IGNORECASE,
        )
        if unclosed:
            body = unclosed.group(1)
            body = re.sub(r"\n?```\s*$", "", body)
            return textwrap.dedent(body).strip()

        return None

    def clean_generated_code(self, generated_code: str) -> str:
        """
        Extract Python code from the LLM response.
        Remove Markdown fences and surrounding prose while preserving legitimate Python constructs.
        """
        text = (generated_code or "").strip()
        if not text:
            return ""

        fenced = self._extract_fenced_blocks(text)
        candidate = fenced if fenced is not None else textwrap.dedent(text).strip()

        if self._is_parseable(candidate):
            return candidate

        # If leading/trailing non-code prose surrounds code (with or without fences), trim only outer prose
        lines = candidate.splitlines()
        start_idx = 0
        for idx, line in enumerate(lines):
            stripped = line.lstrip()
            if _PYTHON_START_PATTERN.match(stripped):
                start_idx = idx
                break

        if start_idx > 0:
            trimmed_leading = textwrap.dedent("\n".join(lines[start_idx:])).strip()
            if self._is_parseable(trimmed_leading):
                return trimmed_leading
            candidate = trimmed_leading
            lines = candidate.splitlines()

        # Trim ONLY unindented trailing natural-language prose lines from the bottom
        # (never drop indented function bodies, defs, asserts, or blank separators).
        trailing_prose_pattern = re.compile(
            r"^(?:note|here|this|these|above|below|output|explanation|summary|---|\*\*\*)\b",
            re.IGNORECASE,
        )
        end_idx = len(lines)
        while end_idx > 1:
            tail = lines[end_idx - 1]
            stripped_tail = tail.strip()
            if not stripped_tail:
                end_idx -= 1
                continue
            is_indented = tail.startswith((" ", "\t"))
            looks_like_code = (
                is_indented
                or bool(_PYTHON_START_PATTERN.match(stripped_tail))
                or any(tok in stripped_tail for tok in ("(", ")", "[", "]", "{", "}", "==", "!=", "="))
            )
            if looks_like_code and not trailing_prose_pattern.match(stripped_tail):
                break
            end_idx -= 1
            trimmed_tail = "\n".join(lines[:end_idx]).strip()
            if trimmed_tail and self._is_parseable(trimmed_tail):
                return trimmed_tail

        return candidate

    def validate_syntax(self, code: str) -> dict:
        """
        Check Python syntax without executing the code and report line details on failure.
        """
        if not (code or "").strip():
            return {
                "valid": False,
                "error": "Empty generated code (line 1)",
                "lineno": 1,
                "offset": 1,
                "text": "",
            }

        try:
            ast.parse(code)

            return {
                "valid": True,
                "error": None,
                "lineno": None,
                "offset": None,
                "text": None,
            }

        except SyntaxError as error:
            detail = f"{error.msg} (line {error.lineno})" if error.lineno else str(error)
            return {
                "valid": False,
                "error": detail,
                "lineno": error.lineno,
                "offset": error.offset,
                "text": (error.text or "").rstrip("\n"),
            }

    def validate_static_analysis(self, code: str) -> dict:
        """
        Detect undefined names using Ruff.
        """
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "ruff",
                    "check",
                    "--select",
                    "F821",
                    "--output-format",
                    "concise",
                    "--stdin-filename",
                    "generated_test.py",
                    "-",
                ],
                input=code,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )

            errors = (result.stdout or "").strip()

            if result.returncode == 0:
                return {
                    "valid": True,
                    "error": None,
                }

            return {
                "valid": False,
                "error": errors or (result.stderr or "").strip(),
            }

        except (subprocess.TimeoutExpired, OSError) as error:
            return {
                "valid": False,
                "error": str(error),
            }

    @staticmethod
    def validate_import_shadowing(code: str) -> dict:
        """Reject module-level definitions that shadow imported callables."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return {"valid": False, "error": "Generated code is not valid Python."}

        imported_names = set()
        defined_names = set()
        for node in tree.body:
            if isinstance(node, ast.Import):
                imported_names.update(
                    alias.asname or alias.name.split(".", 1)[0]
                    for alias in node.names
                )
            elif isinstance(node, ast.ImportFrom):
                imported_names.update(
                    alias.asname or alias.name
                    for alias in node.names
                    if alias.name != "*"
                )
            elif isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef),
            ):
                defined_names.add(node.name)

        shadowed_names = sorted(imported_names & defined_names)
        if shadowed_names:
            return {
                "valid": False,
                "error": (
                    "Generated tests redefine imported symbol(s): "
                    + ", ".join(shadowed_names)
                ),
            }
        return {"valid": True, "error": None}

    def validate(self, generated_code: str) -> dict:
        """
        Clean generated code, validate syntax and perform static analysis.
        """
        cleaned_code = self.clean_generated_code(generated_code)

        syntax_result = self.validate_syntax(cleaned_code)

        if not syntax_result["valid"]:
            return {
                "code": cleaned_code,
                "valid": False,
                "error": syntax_result["error"],
            }

        shadowing_result = self.validate_import_shadowing(cleaned_code)
        if not shadowing_result["valid"]:
            return {
                "code": cleaned_code,
                "valid": False,
                "error": shadowing_result["error"],
            }

        static_result = self.validate_static_analysis(cleaned_code)

        return {
            "code": cleaned_code,
            "valid": static_result["valid"],
            "error": static_result["error"],
        }
