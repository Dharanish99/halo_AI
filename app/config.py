"""Configuration management for Halo AI using Pydantic Settings and Intelligence Layer YAML Config."""

import os
from typing import Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from loguru import logger

from app.intelligence.config import IntelligenceConfig, load_intelligence_config


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    OLLAMA_API_KEY: str = Field(
        default="",
        description="API Key for Ollama Cloud service",
    )
    OLLAMA_BASE_URL: str = Field(
        default="https://ollama.com",
        description="Base URL for Ollama service",
    )
    MODEL: str = Field(
        default="ollama/gpt-oss:120b-cloud",
        description="Default LLM Model identifier for LiteLLM",
    )

    @field_validator("OLLAMA_BASE_URL")
    @classmethod
    def validate_base_url(cls, v: str) -> str:
        """Ensure base URL is non-empty and properly formatted for LiteLLM."""
        if not v or not v.strip():
            return "https://ollama.com"
        v = v.strip().rstrip("/")
        if v.endswith("/api"):
            v = v[:-4]
        return v

    @field_validator("MODEL")
    @classmethod
    def validate_model(cls, v: str) -> str:
        """Ensure model is non-empty."""
        if not v or not v.strip():
            return "ollama/gpt-oss:120b-cloud"
        return v.strip()

    def get_intelligence_config(self) -> IntelligenceConfig:
        """Load and return the Intelligence Layer model registry configuration."""
        return load_intelligence_config()


def get_settings() -> Settings:
    """Retrieve application settings instance with graceful fallback/logging."""
    try:
        settings = Settings()
        logger.debug("Configuration settings successfully loaded.")
        return settings
    except Exception as err:
        logger.error(f"Failed to load application configuration: {err}")
        return Settings(
            OLLAMA_API_KEY=os.getenv("OLLAMA_API_KEY", ""),
            OLLAMA_BASE_URL=os.getenv("OLLAMA_BASE_URL", "https://ollama.com"),
            MODEL=os.getenv("MODEL", "ollama/gpt-oss:120b-cloud"),
        )
