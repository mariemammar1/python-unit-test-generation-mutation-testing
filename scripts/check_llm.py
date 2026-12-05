
from llm.llm_client import LLMClient


client = LLMClient()

prompt = """
You are a Python expert.
Write a Python function called add(a, b)
that returns the sum of two numbers.
Return only the Python code.
"""

print("Sending prompt to Ollama...")

response = client.generate(prompt)

print("\nGenerated response:")
print(response)
