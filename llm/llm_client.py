
import requests


class LLMClient:
    def __init__(
        self,
        model: str = "llama3.1:8b",
        base_url: str = "http://localhost:11434",
    ):
        self.model = model
        self.base_url = base_url

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }

        response = requests.post(
            url,
            json=payload,
            timeout=300,
        )

        print("HTTP Status:", response.status_code)
        print("Ollama error details:", response.text)

        response.raise_for_status()

        result = response.json()

        return result["response"].strip()
