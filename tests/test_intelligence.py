"""Unit tests for Halo AI Intelligence Layer."""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
import litellm

from app.intelligence.prompt import Prompt
from app.intelligence.response import LLMResponse, TokenUsage
from app.intelligence.exceptions import (
    IntelligenceError,
    ProviderUnavailableError,
    ModelNotConfiguredError,
    ModelTimeoutError,
    GenerationFailedError,
)
from app.intelligence.config import (
    ModelRole,
    RoleSpec,
    ProviderConfig,
    IntelligenceConfig,
    load_intelligence_config,
)
from app.intelligence.client import LLMClient
from app.intelligence.router import ModelRouter


# --- Prompt Tests ---

def test_prompt_creation_and_conversion():
    """Test Prompt initialization and conversion helper."""
    p1 = Prompt(user_prompt="Explain microservices", system_prompt="Be concise", temperature=0.5)
    assert p1.user_prompt == "Explain microservices"
    assert p1.system_prompt == "Be concise"
    assert p1.temperature == 0.5

    p2 = Prompt.from_value("Build a web app")
    assert p2.user_prompt == "Build a web app"
    assert p2.system_prompt is None

    messages = p1.to_messages()
    assert len(messages) == 2
    assert messages[0] == {"role": "system", "content": "Be concise"}
    assert messages[1] == {"role": "user", "content": "Explain microservices"}


# --- Config Tests ---

def test_model_role_enum():
    """Test ModelRole enum coercion and validation."""
    assert ModelRole.from_str("planner") == ModelRole.PLANNER
    assert ModelRole.from_str("PRIMARY") == ModelRole.PRIMARY
    assert ModelRole.from_str(ModelRole.CODING) == ModelRole.CODING

    with pytest.raises(ValueError, match="Invalid ModelRole string"):
        ModelRole.from_str("nonexistent_role")


def test_load_intelligence_config_valid(tmp_path):
    """Test loading valid intelligence configuration from YAML file."""
    yaml_content = """
provider:
  default: "custom_provider"
  base_url: "https://custom.api.com"
  timeout_seconds: 45

models:
  primary:
    model: "custom/primary-model"
    provider: "custom_provider"
  planner:
    model: "custom/planner-model"
    provider: "custom_provider"
"""
    config_file = tmp_path / "models.yaml"
    config_file.write_text(yaml_content, encoding="utf-8")

    config = load_intelligence_config(config_file)
    assert config.provider.default == "custom_provider"
    assert config.provider.timeout_seconds == 45
    assert config.get_role_spec(ModelRole.PRIMARY).model == "custom/primary-model"
    assert config.get_role_spec(ModelRole.PLANNER).model == "custom/planner-model"


def test_load_intelligence_config_missing_file():
    """Test fallback when config file is missing."""
    config = load_intelligence_config(Path("non_existent_path.yaml"))
    assert config is not None
    assert ModelRole.PRIMARY in config.models
    assert config.get_role_spec(ModelRole.PRIMARY).model is not None


# --- LLMClient Tests ---

@patch("litellm.completion")
def test_llm_client_execute_success(mock_completion):
    """Test successful LLMClient execution returning structured LLMResponse."""
    mock_choice = MagicMock()
    mock_choice.message.content = "Generated architecture code"
    mock_choice.finish_reason = "stop"
    
    mock_usage = MagicMock()
    mock_usage.prompt_tokens = 10
    mock_usage.completion_tokens = 20
    mock_usage.total_tokens = 30

    mock_resp = MagicMock()
    mock_resp.choices = [mock_choice]
    mock_resp.usage = mock_usage
    mock_completion.return_value = mock_resp

    client = LLMClient()
    role_spec = RoleSpec(model="ollama/gpt-oss:120b-cloud", provider="ollama_cloud")
    prompt = Prompt(user_prompt="Create database schema")

    response = client.execute(prompt=prompt, role_spec=role_spec)

    assert isinstance(response, LLMResponse)
    assert response.content == "Generated architecture code"
    assert response.model == "ollama/gpt-oss:120b-cloud"
    assert response.tokens.total_tokens == 30
    assert response.latency > 0.0


@patch("litellm.completion")
def test_llm_client_timeout_exception(mock_completion):
    """Test LLMClient mapping LiteLLM Timeout to ModelTimeoutError."""
    mock_completion.side_effect = litellm.Timeout("Request timed out", model="test_model", llm_provider="ollama")

    client = LLMClient()
    role_spec = RoleSpec(model="test_model")
    prompt = Prompt(user_prompt="Slow prompt")

    with pytest.raises(ModelTimeoutError, match="timed out"):
        client.execute(prompt=prompt, role_spec=role_spec, raise_on_error=True)


@patch("litellm.completion")
def test_llm_client_provider_unavailable_exception(mock_completion):
    """Test LLMClient mapping APIConnectionError to ProviderUnavailableError."""
    mock_completion.side_effect = litellm.APIConnectionError("Connection refused", model="test_model", llm_provider="ollama")

    client = LLMClient()
    role_spec = RoleSpec(model="test_model")
    prompt = Prompt(user_prompt="Connection prompt")

    with pytest.raises(ProviderUnavailableError, match="unavailable"):
        client.execute(prompt=prompt, role_spec=role_spec, raise_on_error=True)


# --- ModelRouter Tests ---

@patch("app.intelligence.client.LLMClient.execute")
def test_model_router_planner_routing(mock_execute):
    """Test ModelRouter routing to planner role."""
    mock_response = LLMResponse(
        content="Planner output",
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=15),
        latency=0.5,
    )
    mock_execute.return_value = mock_response

    router = ModelRouter()
    resp = router.generate(role=ModelRole.PLANNER, prompt="Plan system architecture")

    assert resp.content == "Planner output"
    mock_execute.assert_called_once()


@patch("app.intelligence.client.LLMClient.execute")
def test_model_router_reviewer_routing(mock_execute):
    """Test ModelRouter routing to reviewer role."""
    mock_response = LLMResponse(
        content="Reviewer output",
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=25),
        latency=0.3,
    )
    mock_execute.return_value = mock_response

    router = ModelRouter()
    resp = router.generate(role=ModelRole.REVIEWER, prompt="Review code design")

    assert resp.content == "Reviewer output"
    mock_execute.assert_called_once()


def test_model_router_invalid_role():
    """Test ModelRouter raising ModelNotConfiguredError for invalid roles."""
    router = ModelRouter()
    with pytest.raises(ModelNotConfiguredError, match="is not configured"):
        router.generate(role="unknown_role", prompt="Hello")
