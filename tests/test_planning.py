"""Unit test suite for Architecture Planning Engine."""

import pytest
import json
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.understanding.models import (
    ProjectContext,
    Requirement,
    RequirementType,
    ReadinessStatus,
)
from app.planning.models import (
    ArchitectureStyle,
    RiskSeverity,
    UrgencyLevel,
    QualityAttribute,
    Boundary,
    IntegrationPoint,
    Subsystem,
    ArchitecturalGoal,
    PlanningDecision,
    ReasoningTrace,
    OpenDecision,
    ArchitecturalRisk,
    PlanMetadata,
    DraftArchitecturalPlan,
    ArchitecturalPlan,
    PlanningResult,
)
from app.planning.validator import PlanValidator
from app.planning.planner import ArchitecturePlanner
from app.planning.exceptions import (
    IncompleteAnalysisError,
    InvalidPlanningResultError,
    PlanningValidationError,
)


# --- ArchitectureStyle Enum Tests ---

def test_architecture_style_enum():
    """Test ArchitectureStyle enum coercion and fallbacks."""
    assert ArchitectureStyle.from_str("Modular Monolith") == ArchitectureStyle.MODULAR_MONOLITH
    assert ArchitectureStyle.from_str("MICROSERVICES") == ArchitectureStyle.MICROSERVICES
    assert ArchitectureStyle.from_str("Event-Driven") == ArchitectureStyle.EVENT_DRIVEN
    assert ArchitectureStyle.from_str("unknown_style") == ArchitectureStyle.MODULAR_MONOLITH


# --- PlanMetadata & Models Tests ---

def test_plan_metadata_creation():
    """Test PlanMetadata UUID, created_at, plan_version, and parent_plan_id."""
    meta = PlanMetadata(analysis_id="test-analysis-123", parent_plan_id="parent-plan-456")
    assert len(meta.plan_id) == 36
    assert meta.analysis_id == "test-analysis-123"
    assert meta.parent_plan_id == "parent-plan-456"
    assert meta.plan_version == "1.0.0"
    assert meta.planner_version == "1.0.0"


def test_architectural_risk_model():
    """Test ArchitecturalRisk model attributes."""
    risk = ArchitecturalRisk(
        risk="High network latency for external video stream",
        severity=RiskSeverity.HIGH,
        rationale="Third-party video service dependency",
        mitigation="Implement client-side buffering and async chunk uploads",
    )
    assert risk.severity == RiskSeverity.HIGH
    assert "buffering" in risk.mitigation


# --- PlanValidator Tests ---

def test_plan_validator_promotion_and_completeness():
    """Test PlanValidator validating DraftArchitecturalPlan and calculating deterministic completeness."""
    validator = PlanValidator()

    context = ProjectContext(
        title="AI Interview Assistant",
        summary="SaaS platform for interviewing candidates.",
        functional_requirements=[
            Requirement(title="Video Answer Recording", description="Record answer"),
            Requirement(title="AI Score Evaluation", description="Evaluate response"),
            Requirement(title="Resume Parsing", description="Parse candidate resume"),
        ],
    )

    draft = DraftArchitecturalPlan(
        architecture_style=ArchitectureStyle.MODULAR_MONOLITH,
        style_reasoning="High cohesion and low initial operational overhead.",
        style_confidence=0.90,
        quality_attributes=[
            QualityAttribute(name="Scalability", priority=1, rationale="Support peak interviewing hours"),
        ],
        major_subsystems=[
            Subsystem(
                name="Interview Execution Engine",
                responsibility="Coordinates interview sessions",
                requirement_refs=["Video Answer Recording"],
            ),
            Subsystem(
                name="AI Evaluation Subsystem",
                responsibility="Computes evaluation metrics",
                requirement_refs=["AI Score Evaluation"],
            ),
            Subsystem(
                name="Candidate Profile Subsystem",
                responsibility="Manages profiles and resumes",
                requirement_refs=["Resume Parsing"],
            ),
        ],
        open_decisions=[
            OpenDecision(decision_area="Database Type", description="Relational vs Document", urgency=UrgencyLevel.HIGH),
        ],
        architectural_risks=[
            ArchitecturalRisk(risk="Third-party latency", severity=RiskSeverity.MEDIUM, rationale="API", mitigation="Queue"),
        ],
    )

    meta = PlanMetadata(analysis_id="analysis-001")

    final_plan, completeness, confidence = validator.validate_and_promote(draft, context, meta)

    assert isinstance(final_plan, ArchitecturalPlan)
    assert final_plan.metadata.plan_id is not None
    assert final_plan.architecture_style == ArchitectureStyle.MODULAR_MONOLITH
    assert completeness >= 0.80
    assert confidence >= 0.80


def test_plan_validator_insufficient_subsystems_raises_exception():
    """Test PlanValidator raises PlanningValidationError if less than 2 subsystems provided."""
    validator = PlanValidator()
    context = ProjectContext(title="Test App")
    draft = DraftArchitecturalPlan(
        major_subsystems=[Subsystem(name="Single System", responsibility="Does everything")]
    )
    meta = PlanMetadata()

    with pytest.raises(PlanningValidationError, match="at least 2 major subsystems"):
        validator.validate_and_promote(draft, context, meta)


# --- ArchitecturePlanner & Readiness Gate Tests ---

def test_planner_readiness_gate_rejection():
    """Test ArchitecturePlanner raises IncompleteAnalysisError on low confidence / non-READY context."""
    planner = ArchitecturePlanner()
    context = ProjectContext(
        title="Unvetted App",
        overall_confidence=0.30,
    )

    with pytest.raises(IncompleteAnalysisError, match="Planning rejected"):
        planner.plan(context, force=False)


@patch("app.intelligence.router.ModelRouter.generate")
def test_planner_successful_plan_generation(mock_router_generate):
    """Test ArchitecturePlanner executing LLM call, parsing JSON draft, and returning PlanningResult."""
    sample_plan_json = {
        "architecture_style": "Modular Monolith",
        "style_reasoning": "Ideal balance of modular boundary isolation and straightforward deployment.",
        "style_confidence": 0.88,
        "quality_attributes": [
            {"name": "Performance", "priority": 1, "rationale": "Sub-200ms API response time"},
            {"name": "Security", "priority": 2, "rationale": "GDPR compliance"},
        ],
        "architectural_goals": [
            {"goal": "Process candidate videos within 30 seconds", "metric_or_target": "SLA < 30s", "requirement_refs": ["Video Answer Processing"]}
        ],
        "system_boundaries": [
            {"name": "Internal Application Boundary", "boundary_type": "Internal", "description": "Core application modules"}
        ],
        "major_subsystems": [
            {
                "name": "Candidate Management Subsystem",
                "responsibility": "Manages candidate records and resume metadata",
                "key_capabilities": ["Resume Storage", "Profile Management"],
                "requirement_refs": ["Resume Parsing"],
                "interacting_subsystems": ["Interview Orchestration Subsystem"]
            },
            {
                "name": "Interview Orchestration Subsystem",
                "responsibility": "Handles live video interview workflows",
                "key_capabilities": ["Session Handling", "Video Stream Ingestion"],
                "requirement_refs": ["Video Answer Processing"],
                "interacting_subsystems": ["Candidate Management Subsystem"]
            }
        ],
        "external_dependencies": ["Abstract Storage Service"],
        "integration_points": [
            {"target_system": "Storage Service", "purpose": "Store video chunks", "mechanism_category": "REST API"}
        ],
        "scalability_considerations": ["Stateless application worker scaling"],
        "security_considerations": ["TLS 1.3 encryption for video data"],
        "deployment_considerations": ["Containerized application deployment"],
        "assumptions": ["Stable network connection during interview"],
        "open_decisions": [
            {"decision_area": "Database Engine", "description": "Select SQL vs NoSQL store", "urgency": "HIGH"}
        ],
        "reasoning_traces": [
            {"decision_topic": "Modular Monolith Style", "reason": "Reduces network latency between subsystems", "evidence": "Single team deployment", "requirement_refs": ["Performance"]}
        ],
        "architectural_risks": [
            {"risk": "Large video payload timeouts", "severity": "MEDIUM", "rationale": "Large file transfers", "mitigation": "Chunked multipart upload"}
        ]
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_plan_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=220),
        latency=1.5,
    )
    mock_router_generate.return_value = mock_response

    planner = ArchitecturePlanner()
    context = ProjectContext(
        title="AI Interview Assistant",
        summary="Automated screening platform.",
        overall_confidence=0.85,
        functional_requirements=[
            Requirement(title="Resume Parsing", description="Parse candidate resume"),
            Requirement(title="Video Answer Processing", description="Process video answer"),
        ],
    )

    result = planner.plan(context=context, analysis_id="analysis-uuid-123")

    assert isinstance(result, PlanningResult)
    assert result.plan.architecture_style == ArchitectureStyle.MODULAR_MONOLITH
    assert len(result.plan.major_subsystems) == 2
    assert result.plan.metadata.analysis_id == "analysis-uuid-123"
    assert result.plan.planning_completeness > 0.50
    assert result.plan.architectural_risks[0].severity == RiskSeverity.MEDIUM
