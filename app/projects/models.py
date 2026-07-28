"""Data models for Project-Centric Engineering Workspace."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ProjectStatus(str, Enum):
    """Current engineering project lifecycle status."""

    IDEATION = "IDEATION"
    IN_PROGRESS = "IN_PROGRESS"
    BLUEPRINT_GENERATED = "BLUEPRINT_GENERATED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class EngineeringGoal(BaseModel):
    """Structured engineering goal and constraints collected during ideation wizard."""

    name: str = Field(..., description="Project name.")
    domain: str = Field(default="SaaS Platform", description="Primary domain e.g. AI/ML, SaaS, Healthcare, IoT, Robotics.")
    description: str = Field(..., description="High-level project description.")
    target_users: List[str] = Field(default_factory=list, description="Target user personas.")
    expected_scale: str = Field(default="Moderate (10k-100k DAU)", description="Expected system load & scale.")
    latency_sla: str = Field(default="Sub-100ms", description="Target response latency requirement.")
    security_requirements: List[str] = Field(default_factory=list, description="Security & compliance requirements.")
    deployment_preference: str = Field(default="Cloud-Native Kubernetes", description="Target deployment environment.")
    offline_support: bool = Field(default=False, description="Whether offline operation is required.")


class ProjectIteration(BaseModel):
    """Individual engineering pipeline iteration for a project."""

    iteration_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    iteration_number: int = Field(default=1, ge=1)
    run_id: str = Field(..., description="Originating pipeline run_id.")
    prompt_idea: str = Field(..., description="Prompt or goal driving this iteration.")
    status: str = Field(default="complete")
    total_duration_seconds: float = Field(default=0.0)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    artifacts: Dict[str, Any] = Field(default_factory=dict, description="Artifact payloads generated in this iteration.")
    summary: str = Field(default="", description="High-level iteration summary.")


class Project(BaseModel):
    """Engineering Project model representing a full software system design lifecycle."""

    project_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(..., description="Project name.")
    domain: str = Field(default="SaaS Platform")
    description: str = Field(..., description="Short description.")
    goal: EngineeringGoal = Field(...)
    status: ProjectStatus = Field(default=ProjectStatus.IN_PROGRESS)
    current_stage: str = Field(default="analyze", description="Current active pipeline stage.")
    completion_percentage: float = Field(default=0.0, ge=0.0, le=100.0)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    current_iteration_number: int = Field(default=1)
    iterations: List[ProjectIteration] = Field(default_factory=list)

    reflection_status: str = Field(default="Pending", description="Pending | Completed | Issues Identified")
    reflection_score: Optional[float] = Field(default=None, description="Overall quality score 0.0-1.0")
    memory_status: str = Field(default="Pending", description="Pending | Ingested")
    artifacts_count: int = Field(default=0)


class ProjectWorkspaceSummary(BaseModel):
    """Comprehensive workspace overview summary for a project."""

    project: Project = Field(...)
    latest_iteration: Optional[ProjectIteration] = None
    architecture_overview: Optional[Dict[str, Any]] = None
    technology_stack: List[Dict[str, Any]] = Field(default_factory=list)
    decisions_summary: List[Dict[str, Any]] = Field(default_factory=list)
    blueprint_summary: Optional[Dict[str, Any]] = None
    reflection_summary: Optional[Dict[str, Any]] = None
    recent_activity: List[Dict[str, Any]] = Field(default_factory=list)
