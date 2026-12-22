
from functools import lru_cache

from openai import OpenAI

from configs.settings import settings
from src.repository_doctor.llm.provider_router import (
    generate_completion,
    generate_completion_with_provider,
)

__all__ = [
    "generate_completion",
    "generate_completion_with_provider",
]
@lru_cache(maxsize=1)
def get_nvidia_client():

    if not settings.NVIDIA_API_KEY:
        raise ValueError(
            "NVIDIA_API_KEY is missing in .env"
        )

    return OpenAI(
        base_url=settings.LLM_BASE_URL,
        api_key=settings.NVIDIA_API_KEY,
        timeout=90.0,
        max_retries=2
    )


def generate_completion(
    system_prompt: str,
    user_prompt: str
) -> str:

    client = get_nvidia_client()

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        temperature=0.2,
        max_tokens=2000,
        stream=False
    )

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError(
            "NVIDIA returned an empty response."
        )

    return content
