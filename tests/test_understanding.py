"""Unit test suite for Project Understanding Engine."""

import pytest
import json
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.understanding.models import (
    ProjectContext,
    AnalysisMetadata,
    AnalysisResult,
    ReadinessStatus,
    QuestionPriority,
    Requirement,
    Constraint,
    Assumption,
    Unknown,
    RequirementType,
)
from app.understanding.clarification import ClarificationEngine
from app.understanding.analyzer import ProjectAnalyzer
from app.understanding.exceptions import (
    InvalidProjectDescriptionError,
    StructuredOutputError,
)


# --- ClarificationEngine Tests ---

def test_deterministic_confidence_calculation():
    """Test deterministic confidence score calculation algorithm."""
    engine = ClarificationEngine()

    # Complete context with users, platforms, requirements, no unknowns
    full_context = ProjectContext(
        title="AI Interview Assistant",
        summary="Complete interview assistant platform.",
        target_users=["Recruiters", "Candidates"],
        platforms=["Web", "Mobile"],
        functional_requirements=[
            Requirement(title="Auth", description="User login", type=RequirementType.FUNCTIONAL),
            Requirement(title="Video", description="Video recording", type=RequirementType.FUNCTIONAL),
            Requirement(title="Report", description="Analysis report", type=RequirementType.FUNCTIONAL),
        ],
        unknowns=[],
        assumptions=[],
    )

    conf_full = engine.calculate_confidence(full_context, raw_prompt_length=100)
    assert conf_full >= 0.85

    # Vague context with High impact unknowns
    vague_context = ProjectContext(
        title="App",
        summary="Some app",
        target_users=[],
        platforms=[],
        functional_requirements=[],
        unknowns=[
            Unknown(topic="Database engine", impact="HIGH"),
            Unknown(topic="Auth method", impact="HIGH"),
        ],
        assumptions=[Assumption(statement="Web app", rationale="Standard")],
    )

    conf_vague = engine.calculate_confidence(vague_context, raw_prompt_length=10)
    assert conf_vague < 0.40


def test_readiness_decision_thresholds():
    """Test readiness evaluation mapping to READY, NEEDS_CLARIFICATION, and INSUFFICIENT_INFORMATION."""
    engine = ClarificationEngine()

    # 1. Ready context
    ready_ctx = ProjectContext(
        title="Payment Gateway API",
        summary="REST API service for processing micro-transactions.",
        target_users=["Developers"],
        platforms=["Cloud"],
        functional_requirements=[
            Requirement(title="Charge API", description="Process charge"),
            Requirement(title="Refund API", description="Process refund"),
            Requirement(title="Webhook", description="Notify event"),
        ],
        unknowns=[],
    )
    questions, readiness, conf = engine.generate_questions_and_eval_readiness(ready_ctx, raw_prompt_length=80)
    assert readiness == ReadinessStatus.READY
    assert conf >= 0.80

    # 2. Needs clarification context
    clarify_ctx = ProjectContext(
        title="E-Commerce Store",
        summary="Online store for selling goods.",
        target_users=["Shoppers"],
        platforms=["Web"],
        functional_requirements=[Requirement(title="Cart", description="Shopping cart")],
        unknowns=[Unknown(topic="Payment processor integration", impact="MEDIUM")],
    )
    questions, readiness, conf = engine.generate_questions_and_eval_readiness(clarify_ctx, raw_prompt_length=50)
    assert readiness == ReadinessStatus.NEEDS_CLARIFICATION

    # 3. Insufficient information context
    insufficient_ctx = ProjectContext(
        title="App",
        summary="",
        unknowns=[Unknown(topic="Core feature set", impact="HIGH")],
    )
    questions, readiness, conf = engine.generate_questions_and_eval_readiness(insufficient_ctx, raw_prompt_length=8)
    assert readiness == ReadinessStatus.INSUFFICIENT_INFORMATION


# --- AnalysisMetadata & Domain Classification Tests ---

def test_analysis_metadata_creation():
    """Test AnalysisMetadata UUID4 and ISO UTC timestamp generation."""
    meta = AnalysisMetadata()
    assert len(meta.analysis_id) == 36  # Valid UUID string length
    assert "T" in meta.created_at  # ISO 8601 timestamp check
    assert meta.schema_version == "1.0.0"


def test_project_context_domain_fields():
    """Test domain classification fields on ProjectContext."""
    ctx = ProjectContext(
        title="HealthAI",
        primary_domain="Healthcare",
        secondary_domains=["AI/ML", "Cloud Computing"],
        tags=["HIPAA", "FastAPI", "Python"],
    )
    assert ctx.primary_domain == "Healthcare"
    assert "AI/ML" in ctx.secondary_domains
    assert "HIPAA" in ctx.tags


# --- ProjectAnalyzer Tests ---

def test_analyzer_empty_idea_raises_exception():
    """Test ProjectAnalyzer raises InvalidProjectDescriptionError for empty input."""
    analyzer = ProjectAnalyzer()
    with pytest.raises(InvalidProjectDescriptionError, match="cannot be empty"):
        analyzer.analyze("   ")


@patch("app.intelligence.router.ModelRouter.generate")
def test_analyzer_successful_json_parsing(mock_router_generate):
    """Test ProjectAnalyzer executing LLM request, parsing JSON, and producing AnalysisResult."""
    sample_json = {
        "title": "AI Interview Assistant",
        "summary": "Platform for conducting automated candidate screening interviews.",
        "project_type": "SaaS Platform",
        "primary_domain": "HR Tech / AI",
        "secondary_domains": ["Developer Tools"],
        "tags": ["AI", "Interview", "FastAPI"],
        "target_users": ["Technical Recruiters", "Job Candidates"],
        "platforms": ["Web"],
        "functional_requirements": [
            {"title": "Video Recording", "description": "Record candidate answers", "category": "Media"},
            {"title": "AI Evaluation", "description": "Analyze candidate responses", "category": "AI"},
        ],
        "non_functional_requirements": [
            {"title": "Security", "description": "Encrypt candidate data", "category": "Security"},
        ],
        "constraints": [
            {"title": "Privacy", "description": "GDPR compliant storage", "category": "Privacy"},
        ],
        "assumptions": [
            {"statement": "Hosted on cloud infrastructure", "rationale": "SaaS model specified"},
        ],
        "unknowns": [
            {"topic": "Authentication vendor", "impact": "MEDIUM"},
        ],
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=150),
        latency=1.2,
    )
    mock_router_generate.return_value = mock_response

    analyzer = ProjectAnalyzer()
    result = analyzer.analyze("Build an AI Interview Assistant")

    assert isinstance(result, AnalysisResult)
    assert result.context.title == "AI Interview Assistant"
    assert result.context.primary_domain == "HR Tech / AI"
    assert "GDPR compliant storage" in result.context.constraints[0].description
    assert result.metadata.schema_version == "1.0.0"
    assert result.readiness in [ReadinessStatus.READY, ReadinessStatus.NEEDS_CLARIFICATION]


@patch("app.intelligence.router.ModelRouter.generate")
def test_analyzer_invalid_json_raises_structured_output_error(mock_router_generate):
    """Test ProjectAnalyzer raising StructuredOutputError on invalid JSON string."""
    mock_response = LLMResponse(
        content="Invalid non-JSON response string from model",
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
    )
    mock_router_generate.return_value = mock_response

    analyzer = ProjectAnalyzer()
    with pytest.raises(StructuredOutputError, match="invalid JSON output"):
        analyzer.analyze("Build something with AI")
