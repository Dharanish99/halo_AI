"""Unit test suite for Blueprint Generation Engine."""

import pytest
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.understanding.models import ProjectContext, Requirement
from app.planning.models import ArchitecturalPlan, PlanMetadata, Subsystem, ArchitectureStyle
from app.decisions.models import ArchitectureDecisionSet, ArchitectureDecisionRecord, DecisionCategory
from app.technology.models import TechnologyDecisionSet, TechnologyDecisionRecord, TechCategory, TechnologyRecommendation, TechnologyProfile
from app.blueprint.models import (
    SectionType,
    BlueprintMetadata,
    BlueprintSection,
    DraftProjectBlueprint,
    ProjectBlueprint,
    BlueprintResult,
)
from app.blueprint.validator import BlueprintValidator
from app.blueprint.exporter import BlueprintExporter
from app.blueprint.engine import BlueprintGenerationEngine
from app.blueprint.exceptions import BlueprintCoverageError, BlueprintGenerationError


# --- Enum and Model Tests ---

def test_section_type_enum():
    """Test SectionType enum values."""
    assert SectionType.EXECUTIVE_SUMMARY.value == "EXECUTIVE_SUMMARY"
    assert SectionType.ARCHITECTURE_OVERVIEW.value == "ARCHITECTURE_OVERVIEW"
    assert SectionType.TECHNOLOGY_STACK.value == "TECHNOLOGY_STACK"
    assert SectionType.DEPLOYMENT_STRATEGY.value == "DEPLOYMENT_STRATEGY"


def test_blueprint_model_creation():
    """Test ProjectBlueprint and BlueprintSection model creation."""
    meta = BlueprintMetadata(
        analysis_id="analysis-123",
        plan_id="plan-456",
        decision_set_id="dec-789",
        technology_set_id="tech-101",
    )

    sec = BlueprintSection(
        section_type=SectionType.EXECUTIVE_SUMMARY,
        title="Executive Summary",
        content="Synthesis of candidate interview SaaS platform.",
        source_artifacts=["ProjectContext", "ArchitecturalPlan"],
        traceability=["Goal: High throughput candidate evaluation"],
        confidence=0.96,
    )

    bp = ProjectBlueprint(
        metadata=meta,
        executive_summary="Synthesis of candidate interview SaaS platform.",
        sections=[sec],
        blueprint_completeness=0.85,
        overall_confidence=0.92,
    )

    assert bp.metadata.analysis_id == "analysis-123"
    assert len(bp.sections) == 1
    assert bp.sections[0].section_type == SectionType.EXECUTIVE_SUMMARY
    assert bp.blueprint_completeness == 0.85


# --- BlueprintValidator Tests ---

def test_blueprint_validator_promotion_and_completeness():
    """Test BlueprintValidator promoting DraftProjectBlueprint and calculating completeness."""
    validator = BlueprintValidator()

    context = ProjectContext(title="Interview Assistant SaaS", summary="AI platform")
    plan = ArchitecturalPlan(
        architecture_style=ArchitectureStyle.MODULAR_MONOLITH,
        metadata=PlanMetadata(analysis_id="analysis-123", plan_id="plan-456"),
    )
    dec_set = ArchitectureDecisionSet(set_id="dec-789")
    tech_set = TechnologyDecisionSet(set_id="tech-101")
    meta = BlueprintMetadata(
        analysis_id="analysis-123",
        plan_id="plan-456",
        decision_set_id="dec-789",
        technology_set_id="tech-101",
    )

    draft = DraftProjectBlueprint(
        executive_summary="Candidate evaluation SaaS blueprint.",
        sections=[
            BlueprintSection(
                section_type=SectionType.EXECUTIVE_SUMMARY,
                title="Executive Summary",
                content="Executive summary details.",
                source_artifacts=["ProjectContext"],
            ),
            BlueprintSection(
                section_type=SectionType.PROJECT_GOALS,
                title="Project Goals",
                content="Goals details.",
                source_artifacts=["ProjectContext"],
            ),
            BlueprintSection(
                section_type=SectionType.ARCHITECTURE_OVERVIEW,
                title="Architecture Overview",
                content="Architecture details.",
                source_artifacts=["ArchitecturalPlan"],
            ),
            BlueprintSection(
                section_type=SectionType.ARCHITECTURAL_DECISIONS,
                title="Architectural Decisions",
                content="ADR details.",
                source_artifacts=["ArchitectureDecisionSet"],
            ),
            BlueprintSection(
                section_type=SectionType.TECHNOLOGY_STACK,
                title="Technology Stack",
                content="Tech stack details.",
                source_artifacts=["TechnologyDecisionSet"],
            ),
        ],
    )

    final_bp, completeness, confidence = validator.validate_and_promote(
        draft, meta, context, plan, dec_set, tech_set
    )

    assert isinstance(final_bp, ProjectBlueprint)
    assert final_bp.metadata.plan_id == "plan-456"
    assert completeness >= 0.50
    assert confidence >= 0.70


def test_validator_insufficient_sections_raises_exception():
    """Test BlueprintValidator raises BlueprintCoverageError if draft contains fewer than 3 sections."""
    validator = BlueprintValidator()
    context = ProjectContext(title="Test")
    plan = ArchitecturalPlan()
    dec_set = ArchitectureDecisionSet()
    tech_set = TechnologyDecisionSet()
    meta = BlueprintMetadata()

    draft = DraftProjectBlueprint(sections=[])

    with pytest.raises(BlueprintCoverageError, match="at least 3 sections"):
        validator.validate_and_promote(draft, meta, context, plan, dec_set, tech_set)


# --- BlueprintExporter Tests ---

def test_blueprint_exporter_markdown_and_json(tmp_path):
    """Test BlueprintExporter rendering Markdown and exporting files."""
    exporter = BlueprintExporter()
    meta = BlueprintMetadata(analysis_id="a1", plan_id="p1", decision_set_id="d1", technology_set_id="t1")
    bp = ProjectBlueprint(
        metadata=meta,
        executive_summary="SaaS AI interview evaluation platform engineering specification.",
        sections=[
            BlueprintSection(
                section_type=SectionType.EXECUTIVE_SUMMARY,
                title="Executive Summary",
                content="Executive summary text.",
                source_artifacts=["ProjectContext"],
            )
        ],
    )

    md_path, json_path = exporter.export(bp, output_dir=tmp_path)

    assert Path(md_path).exists()
    assert Path(json_path).exists()

    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()
        assert "Project Blueprint" in md_text
        assert "Artifact Provenance & Traceability" in md_text

    with open(json_path, "r", encoding="utf-8") as f:
        json_data = json.load(f)
        assert json_data["metadata"]["analysis_id"] == "a1"


# --- BlueprintGenerationEngine Tests ---

@patch("app.intelligence.router.ModelRouter.generate")
def test_blueprint_engine_successful_execution(mock_router_generate, tmp_path):
    """Test BlueprintGenerationEngine executing full synthesis and exporting files."""
    sample_blueprint_json = {
        "executive_summary": "SaaS AI Interview platform blueprint synthesizing requirements, architecture, ADRs, and tech stack.",
        "sections": [
            {
                "section_type": "EXECUTIVE_SUMMARY",
                "title": "Executive Summary",
                "content": "Synthesized executive summary.",
                "source_artifacts": ["ProjectContext", "ArchitecturalPlan"],
                "traceability": ["Goal 1"],
                "confidence": 0.95
            },
            {
                "section_type": "ARCHITECTURE_OVERVIEW",
                "title": "Architecture Overview",
                "content": "Modular monolith architecture overview.",
                "source_artifacts": ["ArchitecturalPlan"],
                "traceability": ["ADR-001"],
                "confidence": 0.92
            },
            {
                "section_type": "TECHNOLOGY_STACK",
                "title": "Technology Stack",
                "content": "Python FastAPI, PostgreSQL, Redis, Next.js.",
                "source_artifacts": ["TechnologyDecisionSet"],
                "traceability": ["TDR-001"],
                "confidence": 0.94
            }
        ]
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_blueprint_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=420),
        latency=3.2,
    )
    mock_router_generate.return_value = mock_response

    engine = BlueprintGenerationEngine()

    context = ProjectContext(title="Interview Assistant SaaS")
    plan = ArchitecturalPlan(metadata=PlanMetadata(analysis_id="a-1", plan_id="p-1"))
    dec_set = ArchitectureDecisionSet(set_id="d-1")
    tech_set = TechnologyDecisionSet(set_id="t-1")

    result = engine.generate_blueprint(
        context=context,
        plan=plan,
        decision_set=dec_set,
        tech_set=tech_set,
        output_dir=tmp_path,
    )

    assert isinstance(result, BlueprintResult)
    assert len(result.blueprint.sections) == 3
    assert result.blueprint_completeness > 0.30
    assert Path(result.markdown_export_path).exists()
    assert Path(result.json_export_path).exists()
