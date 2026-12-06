
import ast
import re
import subprocess
import sys


class TestValidator:
    __test__ = False

    def clean_generated_code(self, generated_code: str) -> str:
        """
        Extract Python code from the LLM response.
        Remove Markdown fences and explanatory text outside the code block.
        """
        generated_code = generated_code.strip()

        match = re.search(
            r"```(?:python)?\s*(.*?)```",
            generated_code,
            re.DOTALL | re.IGNORECASE,
        )

        if match:
            generated_code = match.group(1)

        return generated_code.strip()

    def validate_syntax(self, code: str) -> dict:
        """
        Check Python syntax without executing the code.
        """
        try:
            ast.parse(code)

            return {
                "valid": True,
                "error": None,
            }

        except SyntaxError as error:
            return {
                "valid": False,
                "error": str(error),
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
