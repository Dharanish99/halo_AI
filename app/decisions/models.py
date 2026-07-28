"""Data models for Architecture Decision Engine."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class DecisionCategory(str, Enum):
    """Architectural decision category."""

    STRUCTURE = "STRUCTURE"
    DATA = "DATA"
    COMMUNICATION = "COMMUNICATION"
    SECURITY = "SECURITY"
    SCALABILITY = "SCALABILITY"
    RELIABILITY = "RELIABILITY"
    OBSERVABILITY = "OBSERVABILITY"
    INTEGRATION = "INTEGRATION"
    DEPLOYMENT = "DEPLOYMENT"
    QUALITY = "QUALITY"


class DecisionPriority(str, Enum):
    """Impact priority for architectural decision."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ADRStatus(str, Enum):
    """Status of an Architecture Decision Record."""

    PROPOSED = "PROPOSED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    SUPERSEDED = "SUPERSEDED"
    DEPRECATED = "DEPRECATED"


class RelationshipType(str, Enum):
    """Relationship between ADRs in the decision graph."""

    DEPENDS_ON = "DEPENDS_ON"
    SUPERSEDES = "SUPERSEDES"
    CONFLICTS_WITH = "CONFLICTS_WITH"
    COMPLEMENTS = "COMPLEMENTS"


class Alternative(BaseModel):
    """Alternative architectural option evaluated in ADR."""

    title: str = Field(..., description="Option title.")
    description: str = Field(..., description="Description of the option.")
    pros: List[str] = Field(default_factory=list, description="List of pros/advantages.")
    cons: List[str] = Field(default_factory=list, description="List of cons/disadvantages.")
    suitability_score: float = Field(default=0.7, ge=0.0, le=1.0, description="Suitability score (0.0 - 1.0).")
    reason_for_rejection: Optional[str] = Field(default=None, description="Explicit reason why option was rejected.")


class TradeOffImpact(BaseModel):
    """Detailed trade-off analysis for decision."""

    benefits: List[str] = Field(default_factory=list, description="Key benefits gained.")
    costs: List[str] = Field(default_factory=list, description="Associated costs or compromises.")
    complexity_impact: str = Field(default="Moderate", description="Impact on system complexity.")
    maintainability_impact: str = Field(default="Positive", description="Impact on long-term maintainability.")
    scalability_impact: str = Field(default="Positive", description="Impact on scalability.")
    operational_impact: str = Field(default="Moderate", description="Impact on operational overhead.")


class ADRRelationship(BaseModel):
    """Relationship link between two ADRs in decision graph."""

    target_adr_id: str = Field(..., description="ID or ADR number of related decision.")
    relationship_type: RelationshipType = Field(default=RelationshipType.DEPENDS_ON, description="Type of relationship.")
    description: str = Field(default="", description="Explanation of relationship link.")


class ADRMetadata(BaseModel):
    """Traceability metadata for an Architecture Decision Record."""

    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this ADR.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC creation timestamp.",
    )
    decision_version: str = Field(default="1.0.0", description="ADR version.")
    planner_version: str = Field(default="1.0.0", description="Planner version.")
    analysis_id: str = Field(default="", description="Originating analysis_id.")
    plan_id: str = Field(default="", description="Originating plan_id.")


class ArchitectureDecisionRecord(BaseModel):
    """Strongly typed Architecture Decision Record (ADR)."""

    metadata: ADRMetadata = Field(default_factory=ADRMetadata, description="Traceability metadata.")
    adr_number: int = Field(default=1, ge=1, description="Sequential ADR number.")
    title: str = Field(..., description="Short descriptive title.")
    category: DecisionCategory = Field(default=DecisionCategory.STRUCTURE, description="Decision category.")
    priority: DecisionPriority = Field(default=DecisionPriority.HIGH, description="Architectural priority impact.")
    decision_intent: str = Field(..., description="Architectural objective being optimized e.g. Scalability, Resilience, Latency.")
    constraints_satisfied: List[str] = Field(default_factory=list, description="Constraints or quality requirements satisfied by this decision.")
    status: ADRStatus = Field(default=ADRStatus.ACCEPTED, description="ADR status.")
    context: str = Field(..., description="Context driving this decision.")
    decision: str = Field(..., description="Explicit decision statement.")
    rationale: str = Field(..., description="Why this decision was chosen over alternatives.")
    selected_alternative: str = Field(..., description="Name of selected alternative.")
    alternatives_considered: List[Alternative] = Field(default_factory=list, description="Evaluated alternatives (at least 2).")
    tradeoffs: TradeOffImpact = Field(default_factory=TradeOffImpact, description="Trade-off analysis.")
    requirement_refs: List[str] = Field(default_factory=list, description="Originating requirement references.")
    related_subsystems: List[str] = Field(default_factory=list, description="Subsystems impacted by this decision.")
    risks_addressed: List[str] = Field(default_factory=list, description="Architectural risks addressed.")
    relationships: List[ADRRelationship] = Field(default_factory=list, description="Links to other ADRs.")
    confidence: float = Field(default=0.85, ge=0.0, le=1.0, description="Decision confidence score.")


class DraftArchitectureDecisionSet(BaseModel):
    """Raw unvalidated decision set generated by LLM."""

    decisions: List[ArchitectureDecisionRecord] = Field(default_factory=list)
    overall_reasoning: str = Field(default="")


class ArchitectureDecisionSet(BaseModel):
    """Finalized, validated set of Architecture Decision Records."""

    set_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this decision set.")
    plan_id: str = Field(default="", description="Originating plan_id.")
    analysis_id: str = Field(default="", description="Originating analysis_id.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC creation timestamp.",
    )
    decisions: List[ArchitectureDecisionRecord] = Field(default_factory=list)
    decision_completeness: float = Field(default=0.0, ge=0.0, le=1.0, description="Deterministic decision coverage score.")
    overall_decision_confidence: float = Field(default=0.85, ge=0.0, le=1.0, description="Overall decision set confidence.")
    decision_graph: List[ADRRelationship] = Field(default_factory=list, description="Aggregated relationships graph.")


class DecisionResult(BaseModel):
    """Complete execution output produced by Architecture Decision Engine."""

    metadata: ADRMetadata = Field(default_factory=ADRMetadata)
    decision_set: ArchitectureDecisionSet = Field(...)
    decision_completeness: float = Field(default=0.0, ge=0.0, le=1.0)
    decision_confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    decision_duration_seconds: float = Field(default=0.0)
    model_used: str = Field(default="ollama/gpt-oss:120b-cloud")
    validation_passed: bool = Field(default=True)
