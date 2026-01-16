"""Configuration settings for AutoOps backend."""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # Telemetry Service
    TELEMETRY_URL: str = "http://localhost:8001"
    POLL_INTERVAL_SECONDS: float = 5.0

    # Database
    DATABASE_PATH: Path = Path("./data/autoops.db")

    # Claude API
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-sonnet-4-20250514"

    # Orchestration
    MAX_ACTIONS_PER_CYCLE: int = 3
    ERROR_BACKOFF_SECONDS: float = 10.0
    MAX_RECENT_ACTIONS: int = 5

    # Action Cooldowns (seconds)
    ESCALATE_COOLDOWN: int = 60
    CIRCUIT_BREAKER_COOLDOWN: int = 120

    # Ray/Anyscale
    RAY_ENABLED: bool = True
    RAY_ADDRESS: str = "auto"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
