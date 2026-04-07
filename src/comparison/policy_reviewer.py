import requests
from src.config import OLLAMA_BASE_URL


def review_changes(changes: list) -> str:
    prompt = f"""
You are an insurance domain expert.

Analyze the following policy changes and:
1. Explain risks to policyholder
2. Highlight underwriting impact
3. Suggest optimal decision

Changes:
{changes}
"""

    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/generate",
        json={
            "model": "qwen2.5:latest",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]
