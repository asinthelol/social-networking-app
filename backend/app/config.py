"""
Configuration settings for Social Network Backend
"""

import json
import secrets
import warnings
from os.path import dirname, join
from typing import Annotated, List
from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# Use root .env file
dotenv_path = join(dirname(__file__), '..', '..', '.env')

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Settings
    APP_NAME: str = "Zephyr Social Network"
    DEBUG: bool = False
    
    # Database (SQLite for dev, MySQL for production)
    DATABASE_URL: str = "sqlite:///./database.db"
    
    # CORS
    CORS_ORIGINS: Annotated[List[str], NoDecode] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    
    # Security
    # Signs JWTs. Set a long random value in production, e.g. `python -c "import secrets; print(secrets.token_urlsafe(64))"`
    SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    
    # API
    API_PREFIX: str = "/api"
    
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _parse_cors_origins(cls, value):
        if isinstance(value, str):
            value = value.strip()
            value = json.loads(value) if value.startswith("[") else value.split(",")
        # Browsers send the Origin without a trailing slash, so "http://x/" would never match
        return [origin.strip().rstrip("/") for origin in value if origin.strip()]

    model_config = SettingsConfigDict(
        env_file=dotenv_path,
        case_sensitive=True,
        extra="ignore",
        env_ignore_empty=True,
    )


# Known placeholder values that must never be used to sign tokens
_PLACEHOLDER_SECRETS = {
    "",
    "your-secret-key-change-in-production",
    "your-secret-key-change-this-in-production",
}

settings = Settings()

if settings.SECRET_KEY in _PLACEHOLDER_SECRETS or len(settings.SECRET_KEY) < 32:
    warnings.warn(
        "SECRET_KEY is unset, a placeholder, or too short. Using a random key for this run: "
        "all login tokens will become invalid when the server restarts. Set SECRET_KEY in .env.",
        stacklevel=1,
    )
    settings.SECRET_KEY = secrets.token_urlsafe(64)

if "*" in settings.CORS_ORIGINS:
    warnings.warn(
        'CORS_ORIGINS contains "*" -- any website can call this API from a visitor\'s browser. '
        "Set it to your frontend's origin instead.",
        stacklevel=1,
    )
