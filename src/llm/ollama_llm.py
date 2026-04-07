import requests
from src.config import OLLAMA_BASE_URL


class OllamaLLM:
    def __init__(self, model: str = "qwen2.5:7b"):
        self.model = model
        self.endpoint = f"{OLLAMA_BASE_URL}/api/generate"

    def invoke(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "top_p": 0.9,
                "num_predict": 512,     # keep short & fast
                "repeat_penalty": 1.1
            }
        }

        response = requests.post(
            self.endpoint,
            json=payload,
            timeout=300
        )

        response.raise_for_status()
        return response.json().get("response", "")


def get_llm():
    return OllamaLLM()
