"""Data models for transport-agnostic Capability Layer."""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class CapabilityResponse(BaseModel):
    """Unified response envelope returned by HaloCapabilityEngine."""

    capability_name: str = Field(..., description="Executed capability identifier.")
    status: str = Field(default="SUCCESS", description="Execution status e.g. SUCCESS, REJECTED, ERROR.")
    session_id: str = Field(default="", description="Associated session ID.")
    result_data: Dict[str, Any] = Field(default_factory=dict, description="Structured result data payload.")
    provenance: Dict[str, Any] = Field(default_factory=dict, description="Complete provenance tracking metadata.")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC timestamp.",
    )
    execution_duration_seconds: float = Field(default=0.0)
