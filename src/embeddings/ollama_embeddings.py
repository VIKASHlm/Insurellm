from typing import List
import requests
from src.config import OLLAMA_BASE_URL


class OllamaEmbeddings:
    """
    Custom embedding wrapper for Ollama
    Compatible with LangChain vector stores
    """

    def __init__(self, model: str = "nomic-embed-text"):
        self.model = model
        self.endpoint = f"{OLLAMA_BASE_URL}/api/embeddings"

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        for text in texts:
            embeddings.append(self._embed(text))
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)

    def _embed(self, text: str) -> List[float]:
        payload = {
            "model": self.model,
            "prompt": text
        }

        response = requests.post(self.endpoint, json=payload, timeout=60)
        response.raise_for_status()

        return response.json()["embedding"]
