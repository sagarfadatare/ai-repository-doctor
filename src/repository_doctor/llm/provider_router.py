
import logging
import threading
import time

from configs.settings import settings

from .gemini_provider import GeminiProvider
from .nvidia_provider import NVIDIAProvider
from .ollama_provider import OllamaProvider

logger = logging.getLogger(__name__)

PROVIDERS = {
    "nvidia": NVIDIAProvider,
    "gemini": GeminiProvider,
    "ollama": OllamaProvider,
}

# Provider failure cooldown tracking.
_provider_failures = {}
_provider_lock = threading.Lock()

DEFAULT_COOLDOWN_SECONDS = 120


def get_provider_order():
    primary = settings.LLM_PRIMARY_PROVIDER.lower()

    if primary not in PROVIDERS:
        raise ValueError(f"Unsupported LLM provider: {primary}")

    order = [primary]

    if settings.LLM_FALLBACK_ENABLED:
        order.extend(
            name for name in PROVIDERS
            if name != primary
        )

    return order


def get_cooldown_seconds():
    return getattr(
        settings,
        "PROVIDER_COOLDOWN_SECONDS",
        DEFAULT_COOLDOWN_SECONDS
    )


def is_provider_available(provider_name):
    with _provider_lock:
        failed_until = _provider_failures.get(provider_name)

        if failed_until is None:
            return True

        if time.monotonic() >= failed_until:
            _provider_failures.pop(provider_name, None)
            logger.info(
                "Provider cooldown expired: %s",
                provider_name
            )
            return True

        return False


def mark_provider_failed(provider_name):
    cooldown = get_cooldown_seconds()

    with _provider_lock:
        _provider_failures[provider_name] = (
            time.monotonic() + cooldown
        )

    logger.warning(
        "Provider %s placed in cooldown for %s seconds",
        provider_name,
        cooldown
    )


def mark_provider_success(provider_name):
    with _provider_lock:
        _provider_failures.pop(provider_name, None)


def generate_completion_with_provider(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 1000
):
    errors = []
    provider_order = get_provider_order()

    # Skip recently failed providers when another provider is available.
    available_providers = [
        name for name in provider_order
        if is_provider_available(name)
    ]

    # If every provider is in cooldown, retry all rather than
    # permanently preventing requests.
    if not available_providers:
        logger.warning(
            "All providers are in cooldown. Retrying all providers."
        )
        available_providers = provider_order

    for provider_name in available_providers:

        start_time = time.perf_counter()

        try:
            logger.info(
                "Trying LLM provider: %s",
                provider_name
            )

            provider = PROVIDERS[provider_name]()

            result = provider.generate(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                max_tokens=max_tokens
            )

            elapsed = time.perf_counter() - start_time

            if not result or not result.strip():
                raise RuntimeError("Provider returned an empty response.")

            mark_provider_success(provider_name)

            logger.info(
                "Provider %s succeeded in %.2f seconds",
                provider_name,
                elapsed
            )

            return result, provider_name

        except Exception as error:

            elapsed = time.perf_counter() - start_time

            mark_provider_failed(provider_name)

            message = (
                f"{provider_name}: "
                f"{type(error).__name__}: {error}"
            )

            errors.append(message)

            logger.warning(
                "Provider %s failed after %.2f seconds: %s",
                provider_name,
                elapsed,
                error
            )

    raise RuntimeError(
        "All available LLM providers failed. "
        + " | ".join(errors)
    )


def generate_completion(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 1000
) -> str:

    result, _provider_name = generate_completion_with_provider(
        system_prompt,
        user_prompt,
        max_tokens
    )

    return result
