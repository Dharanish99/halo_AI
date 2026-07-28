"""Smoke tests for LLMClient initialization and generation interface."""

import pytest
from unittest.mock import patch, MagicMock
from app.config import Settings
from app.llm import LLMClient


def test_llm_client_init():
    """Test LLMClient initialization."""
    settings = Settings(MODEL="ollama/llama3", OLLAMA_BASE_URL="https://ollama.com")
    client = LLMClient(settings=settings)
    assert client.settings.MODEL == "ollama/llama3"


def test_llm_generate_empty_prompt():
    """Test ValueError is raised on empty prompt."""
    client = LLMClient()
    with pytest.raises(ValueError, match="Prompt must not be empty"):
        client.generate(prompt="")


@patch("litellm.completion")
def test_llm_generate_success(mock_completion):
    """Test successful LLM text generation with mocked LiteLLM."""
    mock_choice = MagicMock()
    mock_choice.message.content = "Mocked architecture output"
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_completion.return_value = mock_response

    client = LLMClient()
    output = client.generate(prompt="Build a SaaS platform")

    assert output == "Mocked architecture output"
    mock_completion.assert_called_once()
