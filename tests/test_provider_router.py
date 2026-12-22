from unittest.mock import patch

from src.repository_doctor.llm import provider_router


def test_provider_cooldown_skips_failed_provider():

    provider_router._provider_failures.clear()

    calls = []

    class MockNVIDIA:
        def generate(self, **kwargs):
            calls.append("nvidia")
            raise RuntimeError("NVIDIA unavailable")

    class MockGemini:
        def generate(self, **kwargs):
            calls.append("gemini")
            return "Gemini response"

    class MockOllama:
        def generate(self, **kwargs):
            calls.append("ollama")
            return "Ollama response"

    try:
        with (
            patch.dict(
                provider_router.PROVIDERS,
                {
                    "nvidia": MockNVIDIA,
                    "gemini": MockGemini,
                    "ollama": MockOllama,
                },
            ),
            patch.object(provider_router.settings, "LLM_PRIMARY_PROVIDER", "nvidia"),
            patch.object(provider_router.settings, "LLM_FALLBACK_ENABLED", True),
        ):
            first_response, first_provider = (
                provider_router.generate_completion_with_provider("system", "test", 50)
            )

            second_response, second_provider = (
                provider_router.generate_completion_with_provider("system", "test", 50)
            )

        assert first_provider == "gemini"
        assert second_provider == "gemini"
        assert calls.count("nvidia") == 1
        assert first_response == "Gemini response"
        assert second_response == "Gemini response"

    finally:
        provider_router._provider_failures.clear()
