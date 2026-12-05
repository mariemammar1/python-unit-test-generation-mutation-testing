
from tools.test_generator import TestGenerator


class FakeLLMClient:
    def __init__(self, response="def test_example():\n    assert 1 + 1 == 2"):
        self.response = response
        self.last_prompt = None
        self.call_count = 0

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        self.call_count += 1
        return self.response


def test_initial_prompt_contains_source_code():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    source_code = "def add(a, b):\n    return a + b"

    prompt = generator.build_initial_prompt(source_code)

    assert source_code in prompt
    assert "pytest" in prompt
    assert "edge cases" in prompt


def test_improvement_prompt_contains_instructions():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    source_code = "def is_positive(x):\n    return x > 0"

    instructions = [
        {
            "mutant_id": "mutant_1",
            "strategy": "boundary_value_test",
            "instruction": "Test values around the boundary.",
        }
    ]

    prompt = generator.build_improvement_prompt(
        source_code,
        instructions,
    )

    assert source_code in prompt
    assert "Test values around the boundary." in prompt
    assert "surviving mutants" in prompt


def test_initial_generation_calls_llm():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    source_code = "def add(a, b):\n    return a + b"

    result = generator.generate_initial_tests(source_code)

    assert result == llm.response
    assert llm.call_count == 1
    assert source_code in llm.last_prompt


def test_improved_generation_calls_llm():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    source_code = "def is_positive(x):\n    return x > 0"

    instructions = [
        {
            "mutant_id": "mutant_1",
            "strategy": "boundary_value_test",
            "instruction": "Test values around the boundary.",
        }
    ]

    result = generator.generate_improved_tests(
        source_code,
        instructions,
    )

    assert result == llm.response
    assert llm.call_count == 1
    assert "Test values around the boundary." in llm.last_prompt
