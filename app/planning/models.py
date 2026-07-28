"""Data models for Architecture Planning Engine."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ArchitectureStyle(str, Enum):
    """Supported architectural styles."""

    MONOLITH = "Monolith"
    MODULAR_MONOLITH = "Modular Monolith"
    CLIENT_SERVER = "Client-Server"
    EVENT_DRIVEN = "Event-Driven"
    MICROSERVICES = "Microservices"
    LAYERED = "Layered Architecture"
    HEXAGONAL = "Hexagonal Architecture"
    CLEAN_ARCHITECTURE = "Clean Architecture"
    PIPELINE = "Pipeline Architecture"
    HYBRID = "Hybrid Architecture"

    @classmethod
    def from_str(cls, value: "ArchitectureStyle | str") -> "ArchitectureStyle":
        """Coerce string into valid ArchitectureStyle Enum."""
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            val_strip = value.strip()
            for member in cls:
                if member.value.lower() == val_strip.lower() or member.name.lower() == val_strip.lower():
                    return member
        return cls.MODULAR_MONOLITH


class RiskSeverity(str, Enum):
    """Severity of architectural risk."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class UrgencyLevel(str, Enum):
    """Urgency level of open decision."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class QualityAttribute(BaseModel):
    """Prioritized quality attribute."""

    name: str = Field(..., description="Quality attribute name e.g. Performance, Scalability, Security.")
    priority: int = Field(..., ge=1, description="1-based priority ranking.")
    rationale: str = Field(..., description="Why this quality attribute is prioritized.")


class Boundary(BaseModel):
    """System boundary definition."""

    name: str = Field(..., description="Boundary name.")
    boundary_type: str = Field(default="Internal", description="Internal, External, Data, Trust, or Actor boundary.")
    description: str = Field(..., description="Boundary scope and responsibility.")


class IntegrationPoint(BaseModel):
    """Integration point capability."""

    target_system: str = Field(..., description="Target internal or external system.")
    purpose: str = Field(..., description="Integration purpose.")
    mechanism_category: str = Field(default="HTTP/REST API", description="Abstract category e.g. Async Queue, REST API, Event Stream.")


class Subsystem(BaseModel):
    """High-level architectural subsystem (responsibility only, no concrete tech)."""

    name: str = Field(..., description="Subsystem name.")
    responsibility: str = Field(..., description="Primary architectural responsibility.")
    key_capabilities: List[str] = Field(default_factory=list, description="Core capabilities provided.")
    requirement_refs: List[str] = Field(default_factory=list, description="Originating requirement titles or IDs.")
    interacting_subsystems: List[str] = Field(default_factory=list, description="Subsystems this subsystem interacts with.")


class ArchitecturalGoal(BaseModel):
    """Measurable architectural goal."""

    goal: str = Field(..., description="Goal statement.")
    metric_or_target: str = Field(..., description="Measurable target or SLA.")
    requirement_refs: List[str] = Field(default_factory=list, description="Originating requirement references.")


class PlanningDecision(BaseModel):
    """Major planning decision."""

    category: str = Field(..., description="Decision category e.g. Partitioning, Storage Strategy.")
    decision: str = Field(..., description="Decision summary.")
    rationale: str = Field(..., description="Why this decision was made.")
    trade_offs: List[str] = Field(default_factory=list, description="Identified trade-offs.")
    requirement_refs: List[str] = Field(default_factory=list, description="Originating requirement references.")


class ReasoningTrace(BaseModel):
    """Traceability mapping for planning decisions."""

    decision_topic: str = Field(..., description="Topic of the decision.")
    reason: str = Field(..., description="Reasoning statement.")
    evidence: str = Field(..., description="Evidence or constraint driving decision.")
    requirement_refs: List[str] = Field(default_factory=list, description="Originating requirement references.")


class OpenDecision(BaseModel):
    """Unchosen technology area to be decided in Milestone 05."""

    decision_area: str = Field(..., description="Unchosen technology area e.g. Database Type, Caching Strategy.")
    description: str = Field(..., description="What must be evaluated.")
    urgency: UrgencyLevel = Field(default=UrgencyLevel.HIGH, description="Urgency level for decision engine.")


class ArchitecturalRisk(BaseModel):
    """Identified architectural risk and mitigation strategy."""

    risk: str = Field(..., description="Risk description.")
    severity: RiskSeverity = Field(default=RiskSeverity.MEDIUM, description="Severity: HIGH, MEDIUM, LOW.")
    rationale: str = Field(..., description="Why this is a risk.")
    mitigation: str = Field(..., description="Architectural mitigation strategy.")


class PlanMetadata(BaseModel):
    """Extended plan metadata for traceability and versioning."""

    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this plan.")
    analysis_id: str = Field(default="", description="Originating ProjectContext analysis_id.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC creation timestamp.",
    )
    plan_version: str = Field(default="1.0.0", description="Version of the architectural plan.")
    parent_plan_id: Optional[str] = Field(default=None, description="Parent plan ID if iterating.")
    planner_version: str = Field(default="1.0.0", description="Version of the Architecture Planner engine.")


class DraftArchitecturalPlan(BaseModel):
    """Raw unvalidated draft produced by LLM."""

    architecture_style: ArchitectureStyle = Field(default=ArchitectureStyle.MODULAR_MONOLITH)
    style_reasoning: str = Field(default="")
    style_confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    quality_attributes: List[QualityAttribute] = Field(default_factory=list)
    architectural_goals: List[ArchitecturalGoal] = Field(default_factory=list)
    system_boundaries: List[Boundary] = Field(default_factory=list)
    major_subsystems: List[Subsystem] = Field(default_factory=list)
    external_dependencies: List[str] = Field(default_factory=list)
    integration_points: List[IntegrationPoint] = Field(default_factory=list)
    scalability_considerations: List[str] = Field(default_factory=list)
    security_considerations: List[str] = Field(default_factory=list)
    deployment_considerations: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    open_decisions: List[OpenDecision] = Field(default_factory=list)
    reasoning_traces: List[ReasoningTrace] = Field(default_factory=list)
    architectural_risks: List[ArchitecturalRisk] = Field(default_factory=list)


class ArchitecturalPlan(DraftArchitecturalPlan):
    """Finalized validated ArchitecturalPlan."""

    metadata: PlanMetadata = Field(default_factory=PlanMetadata)
    planning_completeness: float = Field(default=0.0, ge=0.0, le=1.0, description="Deterministic requirement coverage metric.")
    planning_confidence: float = Field(default=0.85, ge=0.0, le=1.0, description="Overall planning confidence score.")


class PlanningResult(BaseModel):
    """Complete execution output produced by Architecture Planning Engine."""

    metadata: PlanMetadata = Field(default_factory=PlanMetadata)
    plan: ArchitecturalPlan = Field(...)
    planning_completeness: float = Field(default=0.0, ge=0.0, le=1.0)
    planning_confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    planning_duration_seconds: float = Field(default=0.0)
    model_used: str = Field(default="ollama/gpt-oss:120b-cloud")
    validation_passed: bool = Field(default=True)
