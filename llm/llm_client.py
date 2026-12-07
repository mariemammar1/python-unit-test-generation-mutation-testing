import logging
import os
import time

import requests

logger = logging.getLogger(__name__)

DEFAULT_OLLAMA_TIMEOUT = 300.0
DEFAULT_OLLAMA_NUM_PREDICT = 1024


class OllamaTimeoutError(TimeoutError):
    """Raised when an Ollama generation request exceeds its configured timeout."""


def _resolve_timeout(timeout: float | None) -> float:
    if timeout is not None:
        value = float(timeout)
    else:
        raw = os.environ.get("OLLAMA_TIMEOUT", "").strip()
        value = float(raw) if raw else DEFAULT_OLLAMA_TIMEOUT
    if value <= 0:
        raise ValueError("Ollama timeout must be positive")
    return value


def _resolve_num_predict(num_predict: int | None) -> int:
    if num_predict is not None:
        value = int(num_predict)
    else:
        raw = os.environ.get("OLLAMA_NUM_PREDICT", "").strip()
        value = int(raw) if raw else DEFAULT_OLLAMA_NUM_PREDICT
    if value <= 0:
        raise ValueError("num_predict must be positive")
    return value


class LLMClient:
    def __init__(
        self,
        model: str = "llama3.1:8b",
        base_url: str = "http://localhost:11434",
        timeout: float | None = None,
        num_predict: int | None = None,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = _resolve_timeout(timeout)
        self.num_predict = _resolve_num_predict(num_predict)

    def generate(self, prompt: str, num_predict: int | None = None) -> str:
        url = f"{self.base_url}/api/generate"
        effective_num_predict = (
            _resolve_num_predict(num_predict) if num_predict is not None else self.num_predict
        )

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": effective_num_predict,
            },
        }

        prompt_chars = len(prompt)
        prompt_lines = prompt.count("\n") + 1
        print(
            f"[LLM] Sending request to Ollama (model={self.model}, "
            f"prompt_chars={prompt_chars}, prompt_lines={prompt_lines}, "
            f"timeout={self.timeout:.0f}s, num_predict={effective_num_predict})"
        )

        started_at = time.perf_counter()
        try:
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout,
            )
        except requests.exceptions.Timeout as exc:
            elapsed = time.perf_counter() - started_at
            message = (
                f"Ollama request timed out after {elapsed:.2f}s "
                f"(timeout={self.timeout:.0f}s, prompt_chars={prompt_chars})"
            )
            logger.error(message)
            print(f"[LLM] {message}")
            raise OllamaTimeoutError(message) from exc
        except requests.exceptions.RequestException as exc:
            elapsed = time.perf_counter() - started_at
            message = f"Ollama request failed after {elapsed:.2f}s: {exc}"
            logger.error(message)
            print(f"[LLM] {message}")
            raise RuntimeError(message) from exc

        elapsed = time.perf_counter() - started_at
        print(
            f"[LLM] Ollama responded in {elapsed:.2f}s "
            f"(HTTP {response.status_code})"
        )

        if not response.ok:
            print(f"[LLM] Ollama error details: {response.text}")

        response.raise_for_status()

        result = response.json()
        generated = result["response"].strip()
        print(f"[LLM] Received {len(generated)} chars from Ollama")
        return generated
