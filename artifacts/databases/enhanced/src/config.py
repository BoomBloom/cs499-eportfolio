"""
Environment-driven application configuration for the Grazioso Salvare database service.

Eliminates hardcoded plaintext credentials and raw string-formatted MongoDB URIs by
loading configuration from environment variables and `.env` files via Pydantic Settings.
"""

from __future__ import annotations

import secrets
from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or a local `.env` file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_ENV: str = Field(default="development")

    # MongoDB connection settings
    MONGO_URI: str | None = Field(default=None)
    MONGO_HOST: str = Field(default="localhost")
    MONGO_PORT: int = Field(default=27017, ge=1, le=65535)
    MONGO_DB_NAME: str = Field(default="aac", min_length=1)
    MONGO_COLLECTION: str = Field(default="animals", min_length=1)
    MONGO_AUTH_SOURCE: str = Field(default="aac", min_length=1)
    MONGO_USER: str | None = Field(default=None)
    MONGO_PASSWORD: str | None = Field(default=None)
    MONGO_SERVER_SELECTION_TIMEOUT_MS: int = Field(default=3000, ge=100)

    # JWT Authentication settings
    JWT_SECRET_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32),
        description="HMAC signing key; must be set explicitly via env in production.",
    )
    JWT_ALGORITHM: str = Field(default="HS256")
    JWT_EXPIRE_MINUTES: int = Field(default=60, ge=1, le=1440)

    def build_mongo_uri(self) -> str:
        """Construct a properly escaped MongoDB connection URI without raw %-formatting."""
        if self.MONGO_URI and self.MONGO_URI.strip():
            return self.MONGO_URI.strip()

        if self.MONGO_USER and self.MONGO_PASSWORD:
            encoded_user = quote_plus(self.MONGO_USER)
            encoded_pass = quote_plus(self.MONGO_PASSWORD)
            encoded_auth = quote_plus(self.MONGO_AUTH_SOURCE)
            return (
                f"mongodb://{encoded_user}:{encoded_pass}@"
                f"{self.MONGO_HOST}:{self.MONGO_PORT}/?authSource={encoded_auth}"
            )

        return f"mongodb://{self.MONGO_HOST}:{self.MONGO_PORT}/"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
