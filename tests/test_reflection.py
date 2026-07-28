"""Unit test suite for Reflection & Self-Review Engine."""

import pytest
import json
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan, PlanMetadata
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import ProjectBlueprint, BlueprintMetadata
from app.reflection.models import (
    ReflectionCategory,
    FindingSeverity,
    ReflectionFinding,
    ReflectionMetadata,
    DraftReflectionReport,
    ReflectionReport,
    ReflectionResult,
)
from app.reflection.validator import ReflectionValidator
from app.reflection.engine import ReflectionEngine
from app.reflection.exceptions import ReflectionCoverageError, ReflectionError


# --- Enum and Model Tests ---

def test_reflection_enums():
    """Test ReflectionCategory and FindingSeverity enums."""
    assert ReflectionCategory.ARCHITECTURE.value == "ARCHITECTURE"
    assert ReflectionCategory.TECHNOLOGY.value == "TECHNOLOGY"
    assert ReflectionCategory.CONSISTENCY.value == "CONSISTENCY"
    assert FindingSeverity.CRITICAL.value == "CRITICAL"
    assert FindingSeverity.HIGH.value == "HIGH"


def test_reflection_finding_model_creation():
    """Test ReflectionFinding and ReflectionMetadata model creation."""
    meta = ReflectionMetadata(
        blueprint_id="bp-123",
        analysis_id="a-456",
        plan_id="p-789",
        decision_set_id="d-101",
        technology_set_id="t-202",
    )

    finding = ReflectionFinding(
        category=ReflectionCategory.SECURITY,
        severity=FindingSeverity.HIGH,
        title="Unencrypted Candidate Response Storage",
        description="Candidate video recordings stored in raw S3 buckets without KMS encryption.",
        affected_artifacts=["TechnologyDecisionSet", "ProjectBlueprint"],
        source_references=["TDR-003", "Security Section"],
        recommendation="Enforce S3 Server-Side Encryption with AWS KMS (SSE-KMS).",
        expected_benefit="Enterprise security compliance and candidate data protection.",
        confidence=0.95,
    )

    report = ReflectionReport(
        metadata=meta,
        executive_summary="Design review identified 1 high severity security finding.",
        overall_quality_score=8.4,
        traceability_score=9.0,
        consistency_score=8.5,
        architecture_score=8.6,
        technology_score=8.2,
        reflection_completeness=0.90,
        findings=[finding],
    )

    assert report.metadata.blueprint_id == "bp-123"
    assert len(report.findings) == 1
    assert report.findings[0].category == ReflectionCategory.SECURITY
    assert report.findings[0].severity == FindingSeverity.HIGH
    assert "SSE-KMS" in report.findings[0].recommendation


# --- ReflectionValidator Tests ---

def test_reflection_validator_promotion_deduplication_and_scores():
    """Test ReflectionValidator promoting DraftReflectionReport, deduplicating findings, and calculating sub-scores."""
    validator = ReflectionValidator()

    context = ProjectContext(title="Interview Assistant SaaS")
    plan = ArchitecturalPlan(metadata=PlanMetadata(analysis_id="a-1", plan_id="p-1"))
    dec_set = ArchitectureDecisionSet(set_id="d-1")
    tech_set = TechnologyDecisionSet(set_id="t-1")
    blueprint = ProjectBlueprint(metadata=BlueprintMetadata(blueprint_id="bp-1"))
    meta = ReflectionMetadata(blueprint_id="bp-1", analysis_id="a-1", plan_id="p-1", decision_set_id="d-1", technology_set_id="t-1")

    draft = DraftReflectionReport(
        executive_summary="Senior architect design critique.",
        overall_quality_score=8.8,
        strengths=["Robust async backend framework selection", "Complete requirement traceability"],
        weaknesses=["High operational complexity for video transcode queue"],
        findings=[
            ReflectionFinding(
                category=ReflectionCategory.SCALABILITY,
                severity=FindingSeverity.MEDIUM,
                title="Transcode Worker Queue Bottleneck",
                description="Peak video uploads could saturate single Celery worker pool.",
                affected_artifacts=["ArchitecturalPlan", "TechnologyDecisionSet"],
                source_references=["ADR-002", "TDR-004"],
                recommendation="Autoscale worker pods based on Redis queue depth.",
                expected_benefit="Zero transcode latency spikes.",
            ),
            # Duplicate finding to test deduplication
            ReflectionFinding(
                category=ReflectionCategory.SCALABILITY,
                severity=FindingSeverity.MEDIUM,
                title="Transcode Worker Queue Bottleneck",
                description="Duplicate finding text.",
                recommendation="Autoscale worker pods based on queue depth.",
            ),
        ],
    )

    final_report, quality_score, completeness = validator.validate_and_promote(
        draft, meta, context, plan, dec_set, tech_set, blueprint
    )

    assert isinstance(final_report, ReflectionReport)
    assert len(final_report.findings) == 1  # Deduplicated from 2 to 1
    assert quality_score >= 7.0
    assert completeness >= 0.40
    assert final_report.traceability_score <= 10.0


def test_validator_empty_findings_generates_default_finding():
    """Test ReflectionValidator generates default INFO finding when draft findings array is empty."""
    validator = ReflectionValidator()
    context = ProjectContext(title="Test")
    plan = ArchitecturalPlan()
    dec_set = ArchitectureDecisionSet()
    tech_set = TechnologyDecisionSet()
    blueprint = ProjectBlueprint()
    meta = ReflectionMetadata()

    draft = DraftReflectionReport(findings=[])

    final_report, quality, completeness = validator.validate_and_promote(
        draft, meta, context, plan, dec_set, tech_set, blueprint
    )

    assert len(final_report.findings) == 1
    assert final_report.findings[0].severity == FindingSeverity.INFO


# --- ReflectionEngine Tests ---

@patch("app.intelligence.router.ModelRouter.generate")
def test_reflection_engine_successful_execution(mock_router_generate):
    """Test ReflectionEngine conducting design review and returning ReflectionResult."""
    sample_reflection_json = {
        "executive_summary": "Overall architecture exhibits strong subsystem separation and technology choices.",
        "overall_quality_score": 8.7,
        "strengths": ["Clean FastAPI and PostgreSQL foundation"],
        "weaknesses": ["Observability dashboard lacking log aggregation retention policy"],
        "findings": [
            {
                "category": "OBSERVABILITY",
                "severity": "LOW",
                "title": "Unspecified Log Retention Policy",
                "description": "Log retention window for OpenTelemetry collectors is omitted.",
                "affected_artifacts": ["TechnologyDecisionSet", "ProjectBlueprint"],
                "source_references": ["TDR-005"],
                "recommendation": "Specify 30-day log retention window in vector log exporter config.",
                "expected_benefit": "Controlled storage costs.",
                "confidence": 0.92
            }
        ],
        "recommendations": ["Implement 30-day log retention policy."],
        "risks": ["Log storage volume growth"],
        "improvement_opportunities": ["Add Prometheus alerting rules"]
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_reflection_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=350),
        latency=2.8,
    )
    mock_router_generate.return_value = mock_response

    engine = ReflectionEngine()

    context = ProjectContext(title="Interview Assistant SaaS")
    plan = ArchitecturalPlan(metadata=PlanMetadata(analysis_id="a-1", plan_id="p-1"))
    dec_set = ArchitectureDecisionSet(set_id="d-1")
    tech_set = TechnologyDecisionSet(set_id="t-1")
    blueprint = ProjectBlueprint(metadata=BlueprintMetadata(blueprint_id="bp-1"))

    result = engine.reflect(
        context=context,
        plan=plan,
        decision_set=dec_set,
        tech_set=tech_set,
        blueprint=blueprint,
    )

    assert isinstance(result, ReflectionResult)
    assert len(result.report.findings) == 1
    assert result.overall_quality_score >= 7.0
    assert result.reflection_completeness >= 0.40
