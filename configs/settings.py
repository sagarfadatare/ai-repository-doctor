
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Application settings
    APP_NAME: str = "AI Repository Doctor"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PROVIDER_COOLDOWN_SECONDS: int = 120
    # LLM provider configuration
    LLM_PROVIDER: str = "nvidia"
    LLM_PRIMARY_PROVIDER: str = "nvidia"
    LLM_FALLBACK_ENABLED: bool = True

    # NVIDIA configuration
    NVIDIA_API_KEY: str = ""
    NVIDIA_MODEL: str = "nvidia/nemotron-3.5-bolt-e4b"

    # Keep legacy settings for existing code compatibility
    LLM_MODEL: str = "nvidia/nemotron-3.5-bolt-e4b"
    LLM_BASE_URL: str = "https://integrate.api.nvidia.com/v1"

    # Google Gemini configuration
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Ollama configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434/v1"
    OLLAMA_MODEL: str = "qwen3:4b-instruct"

    # GitHub configuration
    GITHUB_TOKEN: str = ""

    # Repository limits
    MAX_REPOSITORY_FILES: int = 1000
    MAX_FILE_SIZE_KB: int = 500

    # Environment configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
