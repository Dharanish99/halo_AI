"""Data models for Blueprint Generation Engine."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class SectionType(str, Enum):
    """Sections of the Project Blueprint."""

    EXECUTIVE_SUMMARY = "EXECUTIVE_SUMMARY"
    PROJECT_GOALS = "PROJECT_GOALS"
    FUNCTIONAL_REQUIREMENTS = "FUNCTIONAL_REQUIREMENTS"
    NON_FUNCTIONAL_REQUIREMENTS = "NON_FUNCTIONAL_REQUIREMENTS"
    ARCHITECTURE_OVERVIEW = "ARCHITECTURE_OVERVIEW"
    ARCHITECTURAL_DECISIONS = "ARCHITECTURAL_DECISIONS"
    TECHNOLOGY_STACK = "TECHNOLOGY_STACK"
    SYSTEM_COMPONENTS = "SYSTEM_COMPONENTS"
    DATA_FLOW = "DATA_FLOW"
    INTEGRATION_POINTS = "INTEGRATION_POINTS"
    DEPLOYMENT_STRATEGY = "DEPLOYMENT_STRATEGY"
    SECURITY_STRATEGY = "SECURITY_STRATEGY"
    SCALABILITY_STRATEGY = "SCALABILITY_STRATEGY"
    TESTING_STRATEGY = "TESTING_STRATEGY"
    RISKS_AND_MITIGATIONS = "RISKS_AND_MITIGATIONS"
    OPEN_DECISIONS_AND_FUTURE_WORK = "OPEN_DECISIONS_AND_FUTURE_WORK"


class BlueprintMetadata(BaseModel):
    """Traceability metadata for a Project Blueprint."""

    blueprint_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this blueprint.")
    analysis_id: str = Field(default="", description="Originating ProjectContext analysis_id.")
    plan_id: str = Field(default="", description="Originating ArchitecturalPlan plan_id.")
    decision_set_id: str = Field(default="", description="Originating ArchitectureDecisionSet set_id.")
    technology_set_id: str = Field(default="", description="Originating TechnologyDecisionSet set_id.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC creation timestamp.",
    )
    blueprint_version: str = Field(default="1.0.0", description="Blueprint version.")
    generator_version: str = Field(default="1.0.0", description="Blueprint generator engine version.")


class BlueprintSection(BaseModel):
    """Section within the Project Blueprint."""

    section_type: SectionType = Field(..., description="Section type enum.")
    title: str = Field(..., description="Section title.")
    content: str = Field(..., description="Detailed markdown section content synthesized from source artifacts.")
    source_artifacts: List[str] = Field(
        default_factory=list,
        description="Source artifacts referenced (ProjectContext, ArchitecturalPlan, ArchitectureDecisionSet, TechnologyDecisionSet).",
    )
    traceability: List[str] = Field(
        default_factory=list,
        description="Traceability links to requirement titles, ADRs, or TDRs.",
    )
    confidence: float = Field(default=0.95, ge=0.0, le=1.0, description="Section synthesis confidence score.")


class DraftProjectBlueprint(BaseModel):
    """Raw synthesized draft produced by LLM."""

    executive_summary: str = Field(default="", description="High level executive summary of the software project blueprint.")
    sections: List[BlueprintSection] = Field(default_factory=list, description="All blueprint sections.")


class ProjectBlueprint(BaseModel):
    """Finalized validated Project Blueprint model."""

    metadata: BlueprintMetadata = Field(default_factory=BlueprintMetadata)
    executive_summary: str = Field(default="")
    sections: List[BlueprintSection] = Field(default_factory=list)
    blueprint_completeness: float = Field(default=0.0, ge=0.0, le=1.0, description="Deterministic artifact coverage metric.")
    overall_confidence: float = Field(default=0.95, ge=0.0, le=1.0, description="Overall blueprint confidence score.")


class BlueprintResult(BaseModel):
    """Complete execution output produced by Blueprint Generation Engine."""

    metadata: BlueprintMetadata = Field(default_factory=BlueprintMetadata)
    blueprint: ProjectBlueprint = Field(...)
    blueprint_completeness: float = Field(default=0.0, ge=0.0, le=1.0)
    blueprint_confidence: float = Field(default=0.95, ge=0.0, le=1.0)
    markdown_export_path: str = Field(default="", description="File path to exported Markdown blueprint.")
    json_export_path: str = Field(default="", description="File path to exported JSON blueprint.")
    execution_duration_seconds: float = Field(default=0.0)
    model_used: str = Field(default="ollama/gpt-oss:120b-cloud")
    validation_passed: bool = Field(default=True)
