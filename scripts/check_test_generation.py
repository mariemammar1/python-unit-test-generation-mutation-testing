
from llm.llm_client import LLMClient
from tools.test_generator import TestGenerator


source_code = """
def add(a, b):
    return a + b


def is_positive(x):
    return x > 0
"""

llm_client = LLMClient()
test_generator = TestGenerator(llm_client)

print("Generating initial unit tests with Ollama...")

generated_tests = test_generator.generate_initial_tests(source_code)

print("\nGenerated unit tests:")
print(generated_tests)
