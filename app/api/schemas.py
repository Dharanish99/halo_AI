"""Pydantic response schemas for Halo Studio REST API."""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(default="ok")
    version: str = Field(default="0.1.0")
    provider: str = Field(default="ollama_cloud")
    model_count: int = Field(default=0)
    base_url: str = Field(default="")


class DashboardSummaryResponse(BaseModel):
    """Dashboard summary statistics — all sourced from existing MemoryStorage and ToolRegistry."""

    # Engineering Memory
    total_projects: int = Field(default=0, description="Projects ingested into Engineering Memory.")
    total_patterns: int = Field(default=0, description="Extracted reusable architectural patterns.")
    total_lessons: int = Field(default=0, description="Lessons learned stored.")

    # Knowledge Graph
    total_nodes: int = Field(default=0, description="Total Knowledge Graph nodes.")
    total_edges: int = Field(default=0, description="Total Knowledge Graph directed edges.")

    # MCP Platform
    mcp_tools_registered: int = Field(default=0, description="Registered MCP tools.")
    mcp_sessions_active: int = Field(default=0, description="Currently active engineering sessions.")

    # Storage
    memory_storage_path: str = Field(default="", description="Absolute path to memory.json file.")
    memory_storage_exists: bool = Field(default=False, description="Whether memory file exists on disk.")


# ─── Pipeline ───────────────────────────────────────────────────────────────

class PipelineRunRequest(BaseModel):
    """Request body to start an Engineering Pipeline run."""
    idea: str = Field(..., min_length=10, description="Project idea to run through the full engineering pipeline.")
    session_id: str = Field(default="", description="Optional session ID for traceability.")
    force: bool = Field(default=True, description="Whether to bypass readiness gate check for automated pipeline runs.")


class PipelineStageEvent(BaseModel):
    """A single stage completion event streamed over SSE."""
    run_id: str
    stage: str
    stage_index: int
    status: str          # "running" | "success" | "error"
    duration_seconds: float = 0.0
    provenance: Dict[str, Any] = Field(default_factory=dict)
    summary: str = ""   # Short human-readable summary of what was produced
    error: Optional[str] = None


class PipelineRunResponse(BaseModel):
    """Full state of a pipeline run, returned by GET /pipeline/{run_id}."""
    run_id: str
    idea: str
    status: str          # "pending" | "running" | "complete" | "error"
    current_stage: Optional[str] = None
    stages_completed: List[str] = Field(default_factory=list)
    stage_results: Dict[str, Any] = Field(default_factory=dict)
    stage_durations: Dict[str, float] = Field(default_factory=dict)
    stage_summaries: Dict[str, str] = Field(default_factory=dict)
    provenance: Dict[str, Any] = Field(default_factory=dict)
    total_duration_seconds: float = 0.0
    error: Optional[str] = None
    created_at: str = ""
    completed_at: Optional[str] = None


class PipelineStartResponse(BaseModel):
    """Response from POST /pipeline/run — client should then open the SSE stream."""
    run_id: str
    message: str = "Pipeline started. Connect to /events for real-time progress."
