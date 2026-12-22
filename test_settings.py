
from configs.settings import settings

print("Application:", settings.APP_NAME)

print("\nLLM Configuration")
print("Primary provider:", settings.LLM_PRIMARY_PROVIDER)
print("Fallback enabled:", settings.LLM_FALLBACK_ENABLED)

print("\nNVIDIA")
print("Model:", settings.NVIDIA_MODEL)
print("API key configured:", bool(settings.NVIDIA_API_KEY))

print("\nGemini")
print("Model:", settings.GEMINI_MODEL)
print("API key configured:", bool(settings.GEMINI_API_KEY))

print("\nOllama")
print("Model:", settings.OLLAMA_MODEL)
print("URL:", settings.OLLAMA_BASE_URL)
