"""Application configuration."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration loaded from environment variables."""

    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-change-me")
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://samp:samp@db:5432/samp",
    )
    testing: bool = os.getenv("TESTING", "0") == "1"
    session_cookie_name: str = "samp_session"
    rsvp_salt: str = "rsvp-link"
    reminder_salt: str = "reminder"


def load_config() -> AppConfig:
    """Load application config from the process environment."""
    return AppConfig()
