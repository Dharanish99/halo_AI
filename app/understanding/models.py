"""Data models for Project Understanding Engine."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ReadinessStatus(str, Enum):
    """Readiness decision state for execution pipeline."""

    READY = "READY"
    NEEDS_CLARIFICATION = "NEEDS_CLARIFICATION"
    INSUFFICIENT_INFORMATION = "INSUFFICIENT_INFORMATION"


class QuestionPriority(str, Enum):
    """Priority ranking for clarification questions."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class RequirementType(str, Enum):
    """Type of requirement."""

    FUNCTIONAL = "FUNCTIONAL"
    NON_FUNCTIONAL = "NON_FUNCTIONAL"


class Requirement(BaseModel):
    """Single extracted requirement."""

    title: str = Field(..., description="Short summary of the requirement.")
    description: str = Field(..., description="Detailed description.")
    type: RequirementType = Field(default=RequirementType.FUNCTIONAL, description="Functional or Non-functional.")
    category: Optional[str] = Field(default=None, description="Category e.g. Authentication, Performance, Security.")


class Constraint(BaseModel):
    """Software constraint object."""

    title: str = Field(..., description="Constraint name.")
    description: str = Field(..., description="Constraint details.")
    category: str = Field(default="general", description="Category e.g. Budget, Timeline, Technology, Deployment, Privacy.")


class Assumption(BaseModel):
    """Detected assumption object."""

    statement: str = Field(..., description="The assumption statement.")
    rationale: str = Field(..., description="Why this assumption was inferred.")


class Unknown(BaseModel):
    """Detected missing or unknown item."""

    topic: str = Field(..., description="Missing topic or parameter.")
    impact: str = Field(default="HIGH", description="Impact level: HIGH, MEDIUM, or LOW.")


class ClarificationQuestion(BaseModel):
    """Prioritized clarification question generated for missing information."""

    id: int = Field(..., description="Question index starting at 1.")
    question: str = Field(..., description="The clarification question text.")
    rationale: str = Field(..., description="Why this question is important.")
    priority: QuestionPriority = Field(default=QuestionPriority.HIGH, description="Priority impact: HIGH, MEDIUM, LOW.")


class ProjectContext(BaseModel):
    """Structured understanding of the user's software project idea."""

    title: str = Field(default="Untitled Project", description="Concise project title.")
    summary: str = Field(default="", description="Comprehensive summary of project concept.")
    project_type: str = Field(default="Web Application", description="Type e.g. Web App, Mobile App, CLI, SaaS.")
    primary_domain: str = Field(default="Software System", description="Primary industry/technical domain.")
    secondary_domains: List[str] = Field(default_factory=list, description="Secondary or overlapping domains.")
    tags: List[str] = Field(default_factory=list, description="Keywords and technology tags.")
    target_users: List[str] = Field(default_factory=list, description="Target user personas.")
    platforms: List[str] = Field(default_factory=list, description="Target platforms e.g. Web, iOS, Android, Linux.")
    functional_requirements: List[Requirement] = Field(default_factory=list, description="Extracted functional requirements.")
    non_functional_requirements: List[Requirement] = Field(default_factory=list, description="Extracted non-functional requirements.")
    constraints: List[Constraint] = Field(default_factory=list, description="Identified project constraints.")
    assumptions: List[Assumption] = Field(default_factory=list, description="Inferred assumptions.")
    unknowns: List[Unknown] = Field(default_factory=list, description="Identified unknown/missing details.")
    overall_confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="Deterministically calculated confidence score (0.0 - 1.0).")


class AnalysisMetadata(BaseModel):
    """Metadata tracking analysis trace and schema version."""

    analysis_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this analysis run.")
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC timestamp of creation.",
    )
    schema_version: str = Field(default="1.0.0", description="Schema version identifier.")


class AnalysisResult(BaseModel):
    """Complete output produced by the Project Understanding Engine."""

    metadata: AnalysisMetadata = Field(default_factory=AnalysisMetadata, description="Traceability metadata.")
    context: ProjectContext = Field(..., description="Structured ProjectContext object.")
    readiness: ReadinessStatus = Field(..., description="Readiness status decision.")
    clarification_questions: List[ClarificationQuestion] = Field(default_factory=list, description="Prioritized clarification questions (max 10).")
    analysis_duration_seconds: float = Field(default=0.0, description="Analysis execution duration in seconds.")
    model_used: str = Field(default="ollama/gpt-oss:120b-cloud", description="LLM model identifier used for extraction.")
