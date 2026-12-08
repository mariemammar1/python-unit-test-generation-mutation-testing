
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


def test_syntax_repair_prompt_forbids_redefining_source_functions():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    generator.repair_syntax_errors(
        "def checkout(): pass",
        "def checkout(): return 1",
        "undefined name",
        module_name="subject.app",
    )

    assert "Do not copy or redefine any source function or class" in llm.last_prompt
    assert "must be pytest tests whose names start with `test_`" in llm.last_prompt


def test_initial_prompt_adapts_to_custom_module_and_symbols():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    source_code = (
        "def is_leap_year(year):\n"
        "    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)\n"
    )

    prompt = generator.build_initial_prompt(
        source_code,
        module_name="subject.date_utils",
    )

    assert "from subject.date_utils import is_leap_year" in prompt
    assert "subject.calculator" not in prompt
    assert "is_positive" not in prompt


def test_improvement_prompt_adapts_to_custom_class_module():
    llm = FakeLLMClient()
    generator = TestGenerator(llm)

    source_code = "class BankAccount:\n    def deposit(self, amount):\n        return amount\n"
    instructions = [
        {
            "mutant_id": "m1",
            "strategy": "boundary_value_test",
            "instruction": "Test deposit boundary.",
        }
    ]

    prompt = generator.build_improvement_prompt(
        source_code,
        instructions,
        module_name="subject.bank_account",
    )

    assert "from subject.bank_account import BankAccount" in prompt
    assert "subject.calculator" not in prompt
    assert "is_positive" not in prompt
