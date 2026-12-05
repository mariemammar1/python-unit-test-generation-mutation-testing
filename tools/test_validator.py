
import ast
import re


class TestValidator:
    __test__ = False

    def clean_generated_code(self, generated_code: str) -> str:
        """
        Extract Python code from the LLM response.
        Remove Markdown fences and explanatory text outside the code block.
        """
        generated_code = generated_code.strip()

        # Extract code from a Markdown fenced block if present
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

    def validate(self, generated_code: str) -> dict:
        """
        Clean the generated code and validate its syntax.
        """
        cleaned_code = self.clean_generated_code(generated_code)

        syntax_result = self.validate_syntax(cleaned_code)

        return {
            "code": cleaned_code,
            "valid": syntax_result["valid"],
            "error": syntax_result["error"],
        }
