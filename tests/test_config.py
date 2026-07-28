"""Smoke tests for application configuration and Pydantic Settings."""

import os
from app.config import Settings, get_settings


def test_default_settings():
    """Test loading settings with defaults."""
    settings = Settings()
    assert settings.OLLAMA_BASE_URL.startswith("http")
    assert settings.MODEL is not None and len(settings.MODEL) > 0


def test_settings_env_override(monkeypatch):
    """Test environment variable overrides."""
    monkeypatch.setenv("OLLAMA_API_KEY", "test_key_123")
    monkeypatch.setenv("OLLAMA_BASE_URL", "https://custom.ollama.com")
    monkeypatch.setenv("MODEL", "ollama/custom-model")

    settings = get_settings()
    assert settings.OLLAMA_API_KEY == "test_key_123"
    assert settings.OLLAMA_BASE_URL == "https://custom.ollama.com"
    assert settings.MODEL == "ollama/custom-model"


def test_base_url_cleaning():
    """Test URL trailing slash normalization."""
    settings = Settings(OLLAMA_BASE_URL="https://ollama.com/")
    assert settings.OLLAMA_BASE_URL == "https://ollama.com"
