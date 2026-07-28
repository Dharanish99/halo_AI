"""Unit test suite for Architecture Decision Engine."""

import pytest
import json
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.planning.models import (
    ArchitecturalPlan,
    PlanMetadata,
    ArchitectureStyle,
    Subsystem,
    OpenDecision,
    ArchitecturalRisk,
    RiskSeverity,
    UrgencyLevel,
)
from app.decisions.models import (
    DecisionCategory,
    DecisionPriority,
    ADRStatus,
    RelationshipType,
    Alternative,
    TradeOffImpact,
    ADRRelationship,
    ADRMetadata,
    ArchitectureDecisionRecord,
    DraftArchitectureDecisionSet,
    ArchitectureDecisionSet,
    DecisionResult,
)
from app.decisions.validator import ADRValidator
from app.decisions.engine import ArchitectureDecisionEngine
from app.decisions.exceptions import ADRValidationError, DecisionError


# --- Enum and Model Tests ---

def test_decision_category_and_priority_enums():
    """Test DecisionCategory and DecisionPriority enum values."""
    assert DecisionCategory.STRUCTURE.value == "STRUCTURE"
    assert DecisionCategory.DATA.value == "DATA"
    assert DecisionPriority.CRITICAL.value == "CRITICAL"
    assert DecisionPriority.HIGH.value == "HIGH"


def test_adr_model_creation():
    """Test ArchitectureDecisionRecord model creation with decision_intent and constraints_satisfied."""
    adr = ArchitectureDecisionRecord(
        adr_number=1,
        title="Adopt Event-Driven Subsystem Communication",
        category=DecisionCategory.COMMUNICATION,
        priority=DecisionPriority.CRITICAL,
        decision_intent="Resilience & Asynchronous Decoupling",
        constraints_satisfied=["Sub-second event propagation constraint"],
        context="High video payload processing requiring decoupled async ingestion",
        decision="Use asynchronous event streaming capability for video processing events",
        rationale="Decouples ingestion workers from heavy AI inference tasks",
        selected_alternative="Asynchronous Event Stream",
        alternatives_considered=[
            Alternative(
                title="Synchronous HTTP Rest Ingestion",
                description="Direct REST endpoint processing",
                pros=["Simple HTTP implementation"],
                cons=["Tight coupling and worker timeout risk"],
                suitability_score=0.4,
                reason_for_rejection="Risk of request timeout during heavy AI inference spikes",
            ),
            Alternative(
                title="Asynchronous Event Stream",
                description="Decoupled queue worker pattern",
                pros=["Horizontal elasticity and failure isolation"],
                cons=["Slightly higher initial architecture complexity"],
                suitability_score=0.9,
            ),
        ],
        tradeoffs=TradeOffImpact(
            benefits=["High resilience", "Worker elasticity"],
            costs=["Queue operation overhead"],
            complexity_impact="Moderate",
            maintainability_impact="Positive",
            scalability_impact="Positive",
            operational_impact="Moderate",
        ),
        related_subsystems=["Video Ingestion Subsystem", "AI Inference Subsystem"],
        risks_addressed=["Video processing latency exceeding SLA"],
    )

    assert adr.adr_number == 1
    assert adr.decision_intent == "Resilience & Asynchronous Decoupling"
    assert "Sub-second event propagation constraint" in adr.constraints_satisfied
    assert len(adr.alternatives_considered) == 2
    assert adr.alternatives_considered[0].reason_for_rejection is not None


# --- ADRValidator Tests ---

def test_adr_validator_promotion_and_completeness():
    """Test ADRValidator validating DraftArchitectureDecisionSet and calculating deterministic completeness."""
    validator = ADRValidator()

    plan = ArchitecturalPlan(
        architecture_style=ArchitectureStyle.MODULAR_MONOLITH,
        major_subsystems=[
            Subsystem(name="Video Ingestion Subsystem", responsibility="Ingests video streams"),
            Subsystem(name="Evaluation Subsystem", responsibility="Evaluates responses"),
        ],
        open_decisions=[
            OpenDecision(decision_area="Database Type", description="Relational vs Document", urgency=UrgencyLevel.HIGH),
        ],
        architectural_risks=[
            ArchitecturalRisk(risk="Third-party video processing latency", severity=RiskSeverity.HIGH, rationale="API latency", mitigation="Queue"),
        ],
    )

    draft = DraftArchitectureDecisionSet(
        decisions=[
            ArchitectureDecisionRecord(
                adr_number=1,
                title="Adopt Modular Subsystem Isolation",
                category=DecisionCategory.STRUCTURE,
                priority=DecisionPriority.HIGH,
                decision_intent="Maintainability",
                constraints_satisfied=["Modular boundaries"],
                context="System needs isolation",
                decision="Isolate domain subsystems into explicit modules",
                rationale="Prevents tight coupling",
                selected_alternative="Modular Monolith",
                alternatives_considered=[
                    Alternative(title="Monolith", description="Single package", pros=["Simple"], cons=["Tightly coupled"], reason_for_rejection="Coupling"),
                    Alternative(title="Modular Monolith", description="Package isolation", pros=["Clean boundaries"], cons=["Slight complexity"]),
                ],
                related_subsystems=["Video Ingestion Subsystem", "Evaluation Subsystem"],
                risks_addressed=["Third-party video processing latency"],
            )
        ]
    )

    meta = ADRMetadata(plan_id="plan-123", analysis_id="analysis-456")

    final_set, completeness, confidence = validator.validate_and_promote(draft, plan, meta)

    assert isinstance(final_set, ArchitectureDecisionSet)
    assert final_set.plan_id == "plan-123"
    assert completeness >= 0.70
    assert confidence >= 0.70


def test_adr_validator_empty_decisions_raises_exception():
    """Test ADRValidator raises ADRValidationError if draft contains no decisions."""
    validator = ADRValidator()
    plan = ArchitecturalPlan()
    draft = DraftArchitectureDecisionSet(decisions=[])
    meta = ADRMetadata()

    with pytest.raises(ADRValidationError, match="at least 1 Architecture Decision Record"):
        validator.validate_and_promote(draft, plan, meta)


# --- ArchitectureDecisionEngine Tests ---

@patch("app.intelligence.router.ModelRouter.generate")
def test_decision_engine_successful_execution(mock_router_generate):
    """Test ArchitectureDecisionEngine generating ADRs and returning DecisionResult."""
    sample_decisions_json = {
        "overall_reasoning": "Strategy focuses on asynchronous decoupling and domain isolation.",
        "decisions": [
            {
                "adr_number": 1,
                "title": "Adopt Event-Driven Asynchronous Video Ingestion",
                "category": "COMMUNICATION",
                "priority": "CRITICAL",
                "decision_intent": "Resilience & Scalability",
                "constraints_satisfied": ["Process video responses within SLA"],
                "status": "ACCEPTED",
                "context": "Video uploads vary in file size and require background processing.",
                "decision": "Use an asynchronous event stream for video processing tasks.",
                "rationale": "Prevents web server thread blocking and guarantees message durability.",
                "selected_alternative": "Asynchronous Event Queue",
                "alternatives_considered": [
                    {
                        "title": "Synchronous Processing",
                        "description": "Process video on web thread",
                        "pros": ["Simple HTTP logic"],
                        "cons": ["Timeout risk on large files"],
                        "suitability_score": 0.3,
                        "reason_for_rejection": "High failure rate due to web gateway timeouts."
                    },
                    {
                        "title": "Asynchronous Event Queue",
                        "description": "Background worker queue",
                        "pros": ["Elastic worker scaling", "Fault isolation"],
                        "cons": ["Requires queue management"],
                        "suitability_score": 0.95
                    }
                ],
                "tradeoffs": {
                    "benefits": ["Fault isolation", "Elastic worker scaling"],
                    "costs": ["Queue operational management"],
                    "complexity_impact": "Moderate",
                    "maintainability_impact": "Positive",
                    "scalability_impact": "Positive",
                    "operational_impact": "Moderate"
                },
                "requirement_refs": ["Video Answer Recording"],
                "related_subsystems": ["Video Ingestion Subsystem"],
                "risks_addressed": ["Large video payload timeouts"],
                "relationships": [
                    {
                        "target_adr_id": "2",
                        "relationship_type": "COMPLEMENTS",
                        "description": "Complements persistent metadata storage decision"
                    }
                ],
                "confidence": 0.92
            }
        ]
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_decisions_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=250),
        latency=1.8,
    )
    mock_router_generate.return_value = mock_response

    engine = ArchitectureDecisionEngine()
    plan = ArchitecturalPlan(
        metadata=PlanMetadata(plan_id="plan-uuid-999", analysis_id="analysis-uuid-888"),
        architecture_style=ArchitectureStyle.MODULAR_MONOLITH,
        major_subsystems=[
            Subsystem(name="Video Ingestion Subsystem", responsibility="Handles video streams"),
        ],
    )

    result = engine.decide(plan=plan)

    assert isinstance(result, DecisionResult)
    assert len(result.decision_set.decisions) == 1
    assert result.decision_set.decisions[0].priority == DecisionPriority.CRITICAL
    assert result.decision_set.decisions[0].decision_intent == "Resilience & Scalability"
    assert result.decision_set.plan_id == "plan-uuid-999"
    assert result.decision_completeness > 0.50
