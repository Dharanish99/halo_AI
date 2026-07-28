"""MCP Protocol and Session models for Halo MCP Ecosystem."""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List, Union
from pydantic import BaseModel, Field


class MCPTool(BaseModel):
    """MCP Tool Definition Schema."""

    name: str = Field(..., description="Tool identifier e.g. analyze_project.")
    description: str = Field(..., description="Description of tool capability.")
    input_schema: Dict[str, Any] = Field(..., description="JSON Schema for input parameters.")


class MCPRequest(BaseModel):
    """JSON-RPC 2.0 Request Envelope."""

    jsonrpc: str = Field(default="2.0")
    id: Union[str, int, None] = Field(default=1)
    method: str = Field(..., description="MCP Method name e.g. tools/call, tools/list.")
    params: Dict[str, Any] = Field(default_factory=dict)


class MCPErrorDetail(BaseModel):
    """JSON-RPC Error Structure."""

    code: int = Field(..., description="Error code e.g. -32600, -32601, -32603.")
    message: str = Field(..., description="Human readable error message.")
    data: Optional[Dict[str, Any]] = Field(default=None)


class MCPResponse(BaseModel):
    """JSON-RPC 2.0 Response Envelope."""

    jsonrpc: str = Field(default="2.0")
    id: Union[str, int, None] = Field(default=1)
    result: Optional[Dict[str, Any]] = Field(default=None)
    error: Optional[MCPErrorDetail] = Field(default=None)


class SessionDescriptor(BaseModel):
    """State descriptor for an active engineering session."""

    session_id: str = Field(default_factory=lambda: f"sess-{uuid.uuid4().hex[:8]}")
    project_id: str = Field(default="Unassigned")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    active_stage: str = Field(default="INIT", description="Current lifecycle stage: ANALYZED, PLANNED, DECIDED, TECH_SELECTED, BLUEPRINTED, REFLECTED, MEMORIZED.")
    artifacts: Dict[str, Any] = Field(default_factory=dict, description="Artifact references for this session.")
