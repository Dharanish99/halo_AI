"""Smoke tests for CLI command execution via Typer CliRunner."""

from unittest.mock import patch
from typer.testing import CliRunner
from app.cli import app
from app.intelligence import LLMResponse, TokenUsage

runner = CliRunner()


def test_cli_version():
    """Test halo version command output."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "Halo Version" in result.stdout
    assert "Role Model" in result.stdout


def test_cli_health():
    """Test halo health command output."""
    result = runner.invoke(app, ["health"])
    assert result.exit_code == 0
    assert "Halo System Health Check" in result.stdout
    assert "Configuration Status" in result.stdout
    assert "Provider Reachable" in result.stdout


@patch("app.intelligence.router.ModelRouter.generate")
def test_cli_analyze_success(mock_generate):
    """Test halo analyze command execution with mocked ModelRouter generation."""
    mock_json = """{
      "title": "AI Interview Assistant",
      "summary": "Platform for conducting automated candidate screening interviews.",
      "project_type": "SaaS Platform",
      "primary_domain": "HR Tech / AI",
      "secondary_domains": ["Developer Tools"],
      "tags": ["AI", "Interview"],
      "target_users": ["Technical Recruiters", "Job Candidates"],
      "platforms": ["Web"],
      "functional_requirements": [
        {"title": "Video Recording", "description": "Record candidate answers", "category": "Media"}
      ],
      "non_functional_requirements": [
        {"title": "Security", "description": "Encrypt candidate data", "category": "Security"}
      ],
      "constraints": [],
      "assumptions": [],
      "unknowns": []
    }"""
    mock_generate.return_value = LLMResponse(
        content=mock_json,
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=42),
        latency=0.75,
    )

    result = runner.invoke(app, ["analyze", "Build an AI Interview Assistant"])
    assert result.exit_code == 0
    assert "Project Overview" in result.stdout
    assert "AI Interview Assistant" in result.stdout


def test_cli_analyze_empty_arg():
    """Test halo analyze command failure on empty prompt."""
    result = runner.invoke(app, ["analyze", "   "])
    assert result.exit_code != 0
    assert "Error:" in result.stdout

