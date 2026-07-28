"""Unit test suite for Technology Selection Engine."""

import pytest
import json
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.decisions.models import (
    ArchitectureDecisionSet,
    ArchitectureDecisionRecord,
    ADRMetadata,
    DecisionCategory,
    DecisionPriority,
)
from app.technology.models import (
    TechCategory,
    TechPriority,
    ComplexityLevel,
    MaturityLevel,
    TechnologyProfile,
    TechnologyRecommendation,
    SelectionEvidence,
    TechAlternative,
    OperationalAssessment,
    CompatibilityEdge,
    TDRMetadata,
    TechnologyDecisionRecord,
    DraftTechnologyDecisionSet,
    TechnologyDecisionSet,
    TechnologyResult,
)
from app.technology.validator import TechnologyStackValidator
from app.technology.engine import TechnologySelectionEngine
from app.technology.exceptions import TechnologyCoverageError, TechnologySelectionError


# --- Enum and Model Tests ---

def test_technology_enums():
    """Test TechCategory, TechPriority, ComplexityLevel, and MaturityLevel enums."""
    assert TechCategory.BACKEND.value == "BACKEND"
    assert TechCategory.DATABASE.value == "DATABASE"
    assert TechPriority.CRITICAL.value == "CRITICAL"
    assert ComplexityLevel.MODERATE.value == "MODERATE"
    assert MaturityLevel.MATURE.value == "MATURE"


def test_tdr_model_creation():
    """Test TechnologyDecisionRecord model creation with recommendation, profile, and selection_evidence."""
    profile = TechnologyProfile(
        name="PostgreSQL",
        licensing="PostgreSQL License",
        maturity=MaturityLevel.MATURE,
        lifecycle="Current LTS",
        community_support="Global Ecosystem",
        known_limitations=["Requires connection pooling for high concurrency"],
    )

    rec = TechnologyRecommendation(
        profile=profile,
        recommended_name="PostgreSQL",
        version_strategy="Current LTS",
        rationale="Proven relational consistency and JSONB document support.",
    )

    evidence = SelectionEvidence(
        requirement_refs=["Candidate Profile Persistence"],
        adr_refs=["ADR-001"],
        constraints_satisfied=["ACID transaction compliance"],
        quality_attributes_supported=["Data Reliability & Security"],
    )

    tdr = TechnologyDecisionRecord(
        tdr_number=1,
        category=TechCategory.DATABASE,
        priority=TechPriority.CRITICAL,
        recommendation=rec,
        selection_evidence=evidence,
        alternatives_considered=[
            TechAlternative(name="PostgreSQL", version_range="16.x LTS", suitability_score=0.95, advantages=["JSONB", "ACID"]),
            TechAlternative(name="MySQL", version_range="8.0", suitability_score=0.70, advantages=["Widely used"], disadvantages=["Weaker JSON support"], reason_for_rejection="Inflexible document indexing"),
            TechAlternative(name="MongoDB", version_range="7.0", suitability_score=0.60, advantages=["Flexible schema"], disadvantages=["Eventual consistency defaults"], reason_for_rejection="Lacks multi-subsystem ACID joins"),
        ],
        operational_assessment=OperationalAssessment(
            deployment_complexity=ComplexityLevel.MODERATE,
            maintenance_burden=ComplexityLevel.LOW,
            developer_experience="Excellent Python ORM & SQL Tooling",
        ),
    )

    assert tdr.tdr_number == 1
    assert tdr.recommendation.recommended_name == "PostgreSQL"
    assert tdr.recommendation.profile.licensing == "PostgreSQL License"
    assert "ADR-001" in tdr.selection_evidence.adr_refs
    assert len(tdr.alternatives_considered) == 3
    assert tdr.alternatives_considered[1].suitability_score == 0.70


# --- TechnologyStackValidator Tests ---

def test_technology_stack_validator_promotion_and_completeness():
    """Test TechnologyStackValidator validating DraftTechnologyDecisionSet and computing deterministic completeness."""
    validator = TechnologyStackValidator()

    decision_set = ArchitectureDecisionSet(
        set_id="dec-set-123",
        plan_id="plan-456",
        analysis_id="analysis-789",
        decisions=[
            ArchitectureDecisionRecord(
                title="Adopt Modular Architecture",
                category=DecisionCategory.STRUCTURE,
                decision_intent="Maintainability",
                context="System complexity context",
                decision="Adopt Modular Monolith",
                rationale="Isolates subsystem domains",
                selected_alternative="Modular Monolith",
            ),
            ArchitectureDecisionRecord(
                title="Use Relational Data Partitioning",
                category=DecisionCategory.DATA,
                decision_intent="Scalability & Reliability",
                context="Data storage requirements",
                decision="Partition relational data by customer ID",
                rationale="Improves query isolation",
                selected_alternative="Relational Data Partitioning",
            ),
        ],
    )

    draft = DraftTechnologyDecisionSet(
        stack_rationale="High performance Python backend paired with PostgreSQL and React frontend.",
        recommendations=[
            TechnologyDecisionRecord(
                tdr_number=1,
                category=TechCategory.BACKEND,
                priority=TechPriority.CRITICAL,
                recommendation=TechnologyRecommendation(
                    profile=TechnologyProfile(name="FastAPI"),
                    recommended_name="FastAPI",
                    version_strategy="Latest Stable",
                    rationale="High performance async web framework.",
                ),
                selection_evidence=SelectionEvidence(adr_refs=["Adopt Modular Architecture"]),
                alternatives_considered=[
                    TechAlternative(name="FastAPI", suitability_score=0.95),
                    TechAlternative(name="Django", suitability_score=0.70, reason_for_rejection="Slower async throughput"),
                    TechAlternative(name="Flask", suitability_score=0.50, reason_for_rejection="No native async support"),
                ],
            ),
            TechnologyDecisionRecord(
                tdr_number=2,
                category=TechCategory.DATABASE,
                priority=TechPriority.CRITICAL,
                recommendation=TechnologyRecommendation(
                    profile=TechnologyProfile(name="PostgreSQL"),
                    recommended_name="PostgreSQL",
                    version_strategy="Current LTS",
                    rationale="Robust relational engine.",
                ),
                selection_evidence=SelectionEvidence(adr_refs=["Use Relational Data Partitioning"]),
                alternatives_considered=[
                    TechAlternative(name="PostgreSQL", suitability_score=0.95),
                    TechAlternative(name="MySQL", suitability_score=0.70, reason_for_rejection="JSON indexing"),
                    TechAlternative(name="MongoDB", suitability_score=0.60, reason_for_rejection="ACID joins"),
                ],
            ),
        ],
        compatibility_edges=[
            CompatibilityEdge(source_tech="FastAPI", target_tech="PostgreSQL", compatibility_status="COMPATIBLE", notes="Native asyncpg connection pool"),
        ],
    )

    meta = TDRMetadata(decision_set_id="dec-set-123", plan_id="plan-456", analysis_id="analysis-789")

    final_set, completeness, confidence = validator.validate_and_promote(draft, decision_set, meta)

    assert isinstance(final_set, TechnologyDecisionSet)
    assert final_set.decision_set_id == "dec-set-123"
    assert completeness >= 0.50
    assert confidence >= 0.70
    assert len(final_set.compatibility_matrix) == 1


def test_validator_insufficient_recommendations_raises_exception():
    """Test TechnologyStackValidator raises TechnologyCoverageError if draft contains no recommendations."""
    validator = TechnologyStackValidator()
    decision_set = ArchitectureDecisionSet()
    draft = DraftTechnologyDecisionSet(recommendations=[])
    meta = TDRMetadata()

    with pytest.raises(TechnologyCoverageError, match="at least 1 recommendation"):
        validator.validate_and_promote(draft, decision_set, meta)


# --- TechnologySelectionEngine Tests ---

@patch("app.intelligence.router.ModelRouter.generate")
def test_technology_engine_successful_execution(mock_router_generate):
    """Test TechnologySelectionEngine generating TDRs and returning TechnologyResult."""
    sample_tech_json = {
        "stack_rationale": "Python async micro-services with PostgreSQL, Redis, and Next.js frontend.",
        "recommendations": [
            {
                "tdr_number": 1,
                "category": "BACKEND",
                "priority": "CRITICAL",
                "recommendation": {
                    "recommended_name": "FastAPI",
                    "version_strategy": "Latest Stable",
                    "rationale": "High throughput async execution with Pydantic OpenAPI validation.",
                    "profile": {
                        "name": "FastAPI",
                        "licensing": "MIT",
                        "maturity": "MATURE",
                        "lifecycle": "Latest Stable",
                        "community_support": "Very Active",
                        "official_docs_url": "https://fastapi.tiangolo.com",
                        "known_limitations": ["Single thread GIL bound unless worker processes spawned"]
                    }
                },
                "selection_evidence": {
                    "requirement_refs": ["API Response Processing"],
                    "adr_refs": ["ADR-001"],
                    "constraints_satisfied": ["Sub-200ms latency"],
                    "quality_attributes_supported": ["Performance"]
                },
                "alternatives_considered": [
                    {"name": "FastAPI", "version_range": "0.110.x", "suitability_score": 0.95, "advantages": ["Async", "Type safe"]},
                    {"name": "Django REST Framework", "version_range": "3.14", "suitability_score": 0.70, "advantages": ["Batteries included"], "disadvantages": ["Overhead"], "reason_for_rejection": "Higher response latency"},
                    {"name": "Flask", "version_range": "3.0", "suitability_score": 0.50, "advantages": ["Lightweight"], "disadvantages": ["No native async"], "reason_for_rejection": "No native async support"}
                ],
                "operational_assessment": {
                    "deployment_complexity": "LOW",
                    "maintenance_burden": "LOW",
                    "scalability_rating": "Stateless uvicorn worker scaling",
                    "observability_support": "OpenTelemetry middleware",
                    "security_posture": "OAuth2 / JWT middleware",
                    "performance_rating": "High async throughput",
                    "cost_impact": "Low",
                    "developer_experience": "Excellent Pydantic type safety"
                },
                "learning_curve": "LOW",
                "risks": ["GIL limitations"],
                "mitigation": "Scale container workers via Gunicorn/Uvicorn",
                "confidence": 0.94
            }
        ],
        "compatibility_edges": [
            {"source_tech": "FastAPI", "target_tech": "Uvicorn", "compatibility_status": "COMPATIBLE", "notes": "ASGI Server"}
        ]
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_tech_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=280),
        latency=2.1,
    )
    mock_router_generate.return_value = mock_response

    engine = TechnologySelectionEngine()
    decision_set = ArchitectureDecisionSet(
        set_id="dec-set-uuid-777",
        plan_id="plan-uuid-888",
        analysis_id="analysis-uuid-999",
    )

    result = engine.select_technologies(decision_set=decision_set)

    assert isinstance(result, TechnologyResult)
    assert len(result.tech_set.recommendations) == 1
    assert result.tech_set.recommendations[0].recommendation.recommended_name == "FastAPI"
    assert result.tech_set.recommendations[0].recommendation.version_strategy == "Latest Stable"
    assert result.tech_set.decision_set_id == "dec-set-uuid-777"
    assert result.technology_completeness > 0.30
