"""Configuration for the Assessment Authoring AI platform.

Values are loaded from environment variables (``.env`` supported) with safe
defaults for local development.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Assessment Authoring AI"
    api_base_url: str = "/api/v1/"
    debug: bool = False

    default_provider: str = "gemini"
    default_model: str = "gemini-3-flash-preview"
    max_retries: int = 3
    request_timeout_seconds: float = 120.0

    openrouter_api_key: str = ""
    google_api_key: str = ""
    deepseek_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b-instruct"

    prompts_dir: str = "context/prompts"
    generated_dir: str = "generated"

    postgres_dsn: str = "sqlite:///./storage/dev.db"
    redis_url: str = "redis://localhost:6379/0"

    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse the comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


def get_settings() -> Settings:
    """Return a cached application settings instance."""
    return Settings()
