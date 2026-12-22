
from openai import OpenAI

from configs.settings import settings

from .base import BaseLLMProvider


class NVIDIAProvider(BaseLLMProvider):

    def __init__(self):
        if not settings.NVIDIA_API_KEY:
            raise ValueError("NVIDIA_API_KEY is missing.")

        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=settings.NVIDIA_API_KEY,
            timeout=60,
            max_retries=0
        )

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 1000
    ) -> str:

        response = self.client.chat.completions.create(
            model=settings.NVIDIA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=max_tokens,
            stream=False
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("NVIDIA returned an empty response.")

        return content.strip()
