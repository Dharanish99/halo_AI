"""MCP Ecosystem REST routes.

GET /api/v1/mcp        — Server status, tool count, active session metrics, and tool definitions.
GET /api/v1/mcp/tools  — List registered MCP tools with input JSON schemas.
"""

from typing import List, Dict, Any
from fastapi import APIRouter
from app.mcp.server import HaloMCPServer
from app.mcp.registry import ToolRegistry

router = APIRouter()
_mcp_server = HaloMCPServer()


@router.get("/mcp", response_model=Dict[str, Any])
async def get_mcp_status() -> Dict[str, Any]:
    """Get MCP Ecosystem server status, active session count, and registered tools."""
    tools = _mcp_server.registry.list_tools()
    sessions = [s.model_dump() for s in _mcp_server.sessions.list_sessions()]

    return {
        "status": "Ready",
        "protocol_version": "2024-11-05",
        "server_name": "HaloMCPServer",
        "tools_registered_count": len(tools),
        "active_sessions_count": len(sessions),
        "tools": [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.input_schema,
            }
            for t in tools
        ],
        "active_sessions": sessions,
    }


@router.get("/mcp/tools", response_model=List[Dict[str, Any]])
async def list_mcp_tools() -> List[Dict[str, Any]]:
    """List all registered MCP tools with JSON schemas."""
    tools = _mcp_server.registry.list_tools()
    return [
        {
            "name": t.name,
            "description": t.description,
            "input_schema": t.input_schema,
        }
        for t in tools
    ]
