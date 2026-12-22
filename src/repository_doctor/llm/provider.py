
from openai import OpenAI

from configs.settings import settings


def get_llm_client():

    provider = settings.LLM_PROVIDER.lower()

    if provider == "nvidia":

        if not settings.NVIDIA_API_KEY:
            raise ValueError(
                "NVIDIA_API_KEY is missing in .env"
            )

        return OpenAI(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.NVIDIA_API_KEY
        )

    elif provider == "openai":

        return OpenAI(
            api_key=settings.NVIDIA_API_KEY
        )

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )
