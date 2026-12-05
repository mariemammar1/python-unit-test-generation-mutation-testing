class TestGenerator:
    def __init__(self, llm_client):
        self.llm_client = llm_client

    def build_initial_prompt(self, source_code: str) -> str:
        return f"""
You are a Python unit testing expert.

Generate pytest unit tests for the following source code.

Requirements:
- Cover normal cases.
- Cover edge cases.
- Cover boundary values.
- Verify expected behavior.
- Do not modify the source code.
- Return only executable Python test code.

Source code:
{source_code}
"""

    def build_improvement_prompt(
        self,
        source_code: str,
        improvement_instructions: list[dict],
    ) -> str:

        instructions = "\n".join(
            instruction["instruction"]
            for instruction in improvement_instructions
        )

        return f"""
You are a Python unit testing expert.

Improve the existing test suite by generating additional pytest tests.

Requirements:
- Focus on the surviving mutants.
- Follow the improvement instructions.
- Generate tests that distinguish original behavior from mutated behavior.
- Do not modify the source code.
- Return only executable Python test code.

Source code:
{source_code}

Improvement instructions:
{instructions}
"""

    def generate_initial_tests(self, source_code: str) -> str:
        prompt = self.build_initial_prompt(source_code)
        return self.llm_client.generate(prompt)

    def generate_improved_tests(
        self,
        source_code: str,
        improvement_instructions: list[dict],
    ) -> str:

        prompt = self.build_improvement_prompt(
            source_code,
            improvement_instructions,
        )

        return self.llm_client.generate(prompt)