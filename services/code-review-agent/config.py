"""Configuration for code-review-agent."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "code-review-agent"
    SERVICE_PORT: int = 8000
    DAPR_HTTP_PORT: int = 3500
    AI_PROVIDER: str = "anthropic"
    AI_API_KEY: str = ""
    AI_MODEL: str = "claude-sonnet-4-5-20250929"

    class Config:
        env_file = ".env"


settings = Settings()
