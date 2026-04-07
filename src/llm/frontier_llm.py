import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


# ================================
# 🔧 CONFIG
# ================================

DEFAULT_MODEL = "llama-3.1-8b-instant"


# ================================
# 🚀 FRONTIER LLM CLASS
# ================================

class FrontierLLM:
    def __init__(self, model: str = DEFAULT_MODEL, temperature: float = 0.2):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("❌ GROQ_API_KEY not found in environment")

        self.client = Groq(api_key=api_key)
        self.model = model
        self.temperature = temperature

    def invoke(self, prompt: str, system_prompt: str = None) -> str:
        """
        Generic LLM call
        """

        if not system_prompt:
            system_prompt = "You are a professional insurance underwriter."

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
        )

        return response.choices[0].message.content.strip()


# ================================
# 🧠 SINGLETON LLM (IMPORTANT)
# ================================

_llm_instance = None


def get_llm() -> FrontierLLM:
    """
    Returns a singleton LLM instance
    (prevents re-initializing every request)
    """
    global _llm_instance

    if _llm_instance is None:
        _llm_instance = FrontierLLM()

    return _llm_instance