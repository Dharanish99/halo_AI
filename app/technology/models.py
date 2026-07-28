"""Data models for Technology Selection Engine."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class TechCategory(str, Enum):
    """Technology categories for stack selection."""

    BACKEND = "BACKEND"
    FRONTEND = "FRONTEND"
    DATABASE = "DATABASE"
    CACHE = "CACHE"
    MESSAGE_BROKER = "MESSAGE_BROKER"
    SEARCH = "SEARCH"
    OBJECT_STORAGE = "OBJECT_STORAGE"
    AUTHENTICATION = "AUTHENTICATION"
    API = "API"
    AI_FRAMEWORK = "AI_FRAMEWORK"
    ML_FRAMEWORK = "ML_FRAMEWORK"
    VECTOR_DATABASE = "VECTOR_DATABASE"
    OBSERVABILITY = "OBSERVABILITY"
    MONITORING = "MONITORING"
    LOGGING = "LOGGING"
    TESTING = "TESTING"
    CI_CD = "CI_CD"
    DEPLOYMENT = "DEPLOYMENT"
    INFRASTRUCTURE = "INFRASTRUCTURE"


class TechPriority(str, Enum):
    """Architectural priority for technology choice."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ComplexityLevel(str, Enum):
    """Complexity / difficulty level."""

    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"


class MaturityLevel(str, Enum):
    """Ecosystem maturity level."""

    EMERGING = "EMERGING"
    GROWING = "GROWING"
    MATURE = "MATURE"
    LEGACY = "LEGACY"


class TechnologyProfile(BaseModel):
    """Reusable profile detailing technology metadata and capabilities."""

    name: str = Field(..., description="Technology name e.g. PostgreSQL, FastAPI.")
    licensing: str = Field(default="Open Source", description="License type e.g. MIT, Apache 2.0, PostgreSQL License.")
    maturity: MaturityLevel = Field(default=MaturityLevel.MATURE, description="Ecosystem maturity.")
    lifecycle: str = Field(default="Current LTS", description="Standardized lifecycle e.g. Current LTS, Latest Stable.")
    community_support: str = Field(default="Global Ecosystem", description="Community ecosystem support level.")
    official_docs_url: str = Field(default="", description="Official documentation web URL.")
    known_limitations: List[str] = Field(default_factory=list, description="Known operational or architectural limitations.")


class TechnologyRecommendation(BaseModel):
    """Extensible recommendation wrapper containing technology profile and strategy."""

    profile: TechnologyProfile = Field(..., description="Embedded technology profile.")
    recommended_name: str = Field(..., description="Primary recommended technology name.")
    version_strategy: str = Field(
        default="Current LTS",
        description="Standardized version strategy e.g. Current LTS, Latest Stable, Organization-approved version.",
    )
    rationale: str = Field(..., description="Detailed justification for selecting this technology.")


class SelectionEvidence(BaseModel):
    """Traceability evidence supporting technology recommendation."""

    requirement_refs: List[str] = Field(default_factory=list, description="Originating requirement titles.")
    adr_refs: List[str] = Field(default_factory=list, description="Associated ADR numbers/titles from Milestone 05.")
    constraints_satisfied: List[str] = Field(default_factory=list, description="Constraints satisfied.")
    quality_attributes_supported: List[str] = Field(default_factory=list, description="Quality attributes supported.")


class TechAlternative(BaseModel):
    """Alternative technology evaluated against the recommended choice."""

    name: str = Field(..., description="Alternative technology name.")
    version_range: str = Field(default="Latest", description="Version range or release evaluated.")
    suitability_score: float = Field(default=0.7, ge=0.0, le=1.0, description="Comparative suitability score (0.0 - 1.0).")
    advantages: List[str] = Field(default_factory=list, description="Key advantages.")
    disadvantages: List[str] = Field(default_factory=list, description="Key disadvantages.")
    reason_for_rejection: Optional[str] = Field(default=None, description="Explicit reason for rejection.")


class OperationalAssessment(BaseModel):
    """Operational evaluation metrics for selected technology."""

    deployment_complexity: ComplexityLevel = Field(default=ComplexityLevel.MODERATE)
    maintenance_burden: ComplexityLevel = Field(default=ComplexityLevel.MODERATE)
    scalability_rating: str = Field(default="High Horizontal Elasticity")
    observability_support: str = Field(default="OpenTelemetry & Native Metrics")
    security_posture: str = Field(default="Enterprise Grade TLS & RBAC")
    performance_rating: str = Field(default="Sub-millisecond Latency")
    cost_impact: str = Field(default="Open Source / Low Infrastructure Cost")
    developer_experience: str = Field(default="High Type Safety & Tooling")


class TDRMetadata(BaseModel):
    """Traceability metadata for a Technology Decision Record."""

    tdr_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this TDR.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC creation timestamp.",
    )
    tech_version: str = Field(default="1.0.0", description="TDR version.")
    decision_set_id: str = Field(default="", description="Originating ArchitectureDecisionSet set_id.")
    plan_id: str = Field(default="", description="Originating plan_id.")
    analysis_id: str = Field(default="", description="Originating analysis_id.")


class TechnologyDecisionRecord(BaseModel):
    """Strongly typed Technology Decision Record (TDR)."""

    metadata: TDRMetadata = Field(default_factory=TDRMetadata)
    tdr_number: int = Field(default=1, ge=1, description="Sequential TDR number.")
    category: TechCategory = Field(default=TechCategory.BACKEND, description="Technology stack category.")
    priority: TechPriority = Field(default=TechPriority.HIGH, description="Selection priority impact.")
    recommendation: TechnologyRecommendation = Field(..., description="Technology recommendation wrapper.")
    selection_evidence: SelectionEvidence = Field(default_factory=SelectionEvidence, description="Traceability evidence.")
    alternatives_considered: List[TechAlternative] = Field(default_factory=list, description="Evaluated alternatives (at least 3).")
    operational_assessment: OperationalAssessment = Field(default_factory=OperationalAssessment)
    learning_curve: ComplexityLevel = Field(default=ComplexityLevel.MODERATE)
    risks: List[str] = Field(default_factory=list, description="Identified adoption risks.")
    mitigation: str = Field(default="", description="Risk mitigation strategy.")
    confidence: float = Field(default=0.88, ge=0.0, le=1.0, description="Recommendation confidence score.")


class CompatibilityEdge(BaseModel):
    """Inter-technology stack compatibility link."""

    source_tech: str = Field(..., description="Source technology name.")
    target_tech: str = Field(..., description="Target technology name.")
    compatibility_status: str = Field(default="COMPATIBLE", description="COMPATIBLE, CONDITIONALLY_COMPATIBLE, or INCOMPATIBLE.")
    notes: str = Field(default="", description="Compatibility notes or integration pattern.")


class DraftTechnologyDecisionSet(BaseModel):
    """Raw unvalidated technology set generated by LLM."""

    recommendations: List[TechnologyDecisionRecord] = Field(default_factory=list)
    stack_rationale: str = Field(default="")
    compatibility_edges: List[CompatibilityEdge] = Field(default_factory=list)


class TechnologyDecisionSet(BaseModel):
    """Finalized validated Technology Decision Set."""

    set_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this technology set.")
    decision_set_id: str = Field(default="", description="Originating ArchitectureDecisionSet set_id.")
    plan_id: str = Field(default="", description="Originating plan_id.")
    analysis_id: str = Field(default="", description="Originating analysis_id.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC creation timestamp.",
    )
    recommendations: List[TechnologyDecisionRecord] = Field(default_factory=list)
    technology_completeness: float = Field(default=0.0, ge=0.0, le=1.0, description="Deterministic stack coverage metric.")
    overall_stack_confidence: float = Field(default=0.88, ge=0.0, le=1.0, description="Overall stack recommendation confidence.")
    compatibility_matrix: List[CompatibilityEdge] = Field(default_factory=list, description="Full inter-stack compatibility matrix.")


class TechnologyResult(BaseModel):
    """Complete execution output produced by Technology Selection Engine."""

    metadata: TDRMetadata = Field(default_factory=TDRMetadata)
    tech_set: TechnologyDecisionSet = Field(...)
    technology_completeness: float = Field(default=0.0, ge=0.0, le=1.0)
    stack_confidence: float = Field(default=0.88, ge=0.0, le=1.0)
    execution_duration_seconds: float = Field(default=0.0)
    model_used: str = Field(default="ollama/gpt-oss:120b-cloud")
    validation_passed: bool = Field(default=True)
