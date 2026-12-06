class TestGenerator:
    def __init__(self, llm_client):
        self.llm_client = llm_client

    def build_initial_prompt(self, source_code: str) -> str:
        return f"""
        You are a Python software testing expert.

        Analyze the source code carefully before generating tests.

        Your task is to generate a complete pytest test file that verifies
        the actual behavior of the given Python functions.

        Rules:
        - Generate tests only for functions present in the source code.
        - Import functions from subject.calculator.
        - Use this import:
        from subject.calculator import add, subtract, is_positive
        - Use pytest when needed.
        - Test normal behavior, boundary cases, and edge cases.
        - Test positive, negative, zero, and floating-point inputs when relevant.
        - Calculate expected results by executing the logic mentally step by step.
        - For subtraction, the result is always the first operand minus the second.
        - For floating-point results, use pytest.approx().
        - Do not invent exceptions or unsupported behaviors.
        - Do not test division errors unless the source performs division.
        - Do not expect TypeError unless the actual operation raises it.
        - Do not redefine the tested functions.
        - Do not modify the source code.
        - Do not include explanations or Markdown code fences.
        - Return only executable Python code.
        - For subtraction, always calculate first_operand - second_operand.
        - Example: subtract(0, 7) must return -7.
        - Example: subtract(-5, 7) must return -12.
        - Never reverse the operands.
        - For floating-point results, use pytest.approx().
        - Check every expected value mathematically before generating the test.
        Example:
        def subtract(a, b):
            return a - b

        Correct tests:
        assert subtract(5, 3) == 2
        assert subtract(0, 7) == -7
        assert subtract(-5, 7) == -12
        - If you use pytest.approx(), you MUST include "import pytest" at the beginning of the generated test file.
        - Always include every required import used in the generated tests.

        Source code:
        {source_code}
        """
    def build_improvement_prompt(
        self,
        source_code: str,
        improvement_instructions: list[dict]
    ) -> str:

        instructions_text = "\n".join(
            f"- Mutant ID: {instruction.get('mutant_id', 'unknown')}\n"
            f"  Strategy: {instruction.get('strategy', 'general_test')}\n"
            f"  Instruction: {instruction.get('instruction', '')}"
            for instruction in improvement_instructions
        )

        return f"""
    You are an expert Python software testing engineer.

    Your task is to generate additional pytest tests that kill the
    surviving mutants while preserving the original program behavior.

    SOURCE CODE:
    {source_code}

    SURVIVING MUTANTS AND TEST IMPROVEMENT INSTRUCTIONS:
    {instructions_text}

    MANDATORY RULES:

    1. Analyze the original source code and each mutant carefully.
    2. Generate tests that verify ONLY the correct original behavior.
    3. Never write contradictory assertions.
    4. Never assert that the original function should behave like a mutant.
    5. Choose input values that distinguish the original code from the mutant.
    6. For boundary mutations, test the exact boundary value.
    7. Include all necessary imports:
    from subject.calculator import add, subtract, is_positive
    8. Use pytest when needed.
    9. Do not redefine the original functions.
    10. Do not modify the source code.
    11. Do not invent exceptions or unsupported behavior.
    12. Generate only valid, executable pytest code.
    13. Return a COMPLETE test file containing the existing relevant tests
        and the new tests needed to kill the surviving mutants.
    14. Do not include explanations or Markdown code fences.

    IMPORTANT EXAMPLE:

    Original:
        def is_positive(x):
            return x > 0

    Mutant:
        def is_positive(x):
            return x > 1

    Correct discriminating test:
        def test_is_positive_with_one():
            assert is_positive(1) is True

    This test must verify the original behavior.
    Do not generate contradictory assertions such as:
        assert is_positive(5) is True
        assert is_positive(5) is False

    Return only the complete Python test file.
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