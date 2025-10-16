"""
Application Configuration

Loads configuration from environment variables.
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    PROJECT_NAME: str = "Backend API"
    ENVIRONMENT: str = "development"
    PORT: int = 3000

    # Database
    DATABASE_URL: str = "postgresql://appuser:appuserPassword@localhost:5432/myapp"

    # Security
    JWT_SECRET: str = "your-secret-key-change-this"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # API Key for service-to-service auth (e.g., n8n)
    API_KEY: str = "your-api-key-change-this"

    # Additional settings
    DOCKER_ENV: bool = False  # Set to True in docker-compose.yml

    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3001",
        "http://localhost:3000",
        "https://your_domain.com",
    ]

    model_config = SettingsConfigDict(
        env_file=".env" if not os.getenv("DOCKER_ENV") else None,  # Only use .env locally
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignore extra env vars from Docker
    )


# Create settings instance
settings = Settings()
