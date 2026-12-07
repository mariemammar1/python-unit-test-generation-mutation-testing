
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

        # Trim trailing prose lines after code only if doing so yields valid Python syntax
        for end_idx in range(len(lines) - 1, 0, -1):
            tail_line = lines[end_idx].strip()
            if not tail_line or not _PYTHON_START_PATTERN.match(tail_line):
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

        static_result = self.validate_static_analysis(cleaned_code)

        return {
            "code": cleaned_code,
            "valid": static_result["valid"],
            "error": static_result["error"],
        }
