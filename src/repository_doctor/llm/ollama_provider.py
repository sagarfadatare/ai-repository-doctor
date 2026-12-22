from openai import OpenAI

from configs.settings import settings

from .base import BaseLLMProvider


class OllamaProvider(BaseLLMProvider):
    def __init__(self):
        self.client = OpenAI(
            base_url=settings.OLLAMA_BASE_URL,
            api_key="ollama",
            timeout=120,
            max_retries=0,
        )

    def generate(
        self, system_prompt: str, user_prompt: str, max_tokens: int = 1000
    ) -> str:

        response = self.client.chat.completions.create(
            model=settings.OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=max_tokens,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Ollama returned an empty response.")

        return content.strip()
