"""MCP Ecosystem & Engineering Platform Package for Halo AI."""

from app.mcp.models import (
    MCPTool,
    MCPRequest,
    MCPResponse,
    MCPErrorDetail,
    SessionDescriptor,
)
from app.mcp.exceptions import (
    MCPError,
    SessionError,
    ToolExecutionError,
    InvalidRequestError,
)
from app.mcp.session import SessionManager
from app.mcp.registry import ToolRegistry
from app.mcp.server import HaloMCPServer

__all__ = [
    "MCPTool",
    "MCPRequest",
    "MCPResponse",
    "MCPErrorDetail",
    "SessionDescriptor",
    "MCPError",
    "SessionError",
    "ToolExecutionError",
    "InvalidRequestError",
    "SessionManager",
    "ToolRegistry",
    "HaloMCPServer",
]
