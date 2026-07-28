"""Typed exceptions for MCP Ecosystem."""

from app.intelligence.exceptions import IntelligenceError


class MCPError(IntelligenceError):
    """Base exception for MCP Layer errors."""
    pass


class SessionError(MCPError):
    """Raised when session lookup, state violation, or isolation failure occurs."""
    pass


class ToolExecutionError(MCPError):
    """Raised when executing an MCP tool fails."""
    pass


class InvalidRequestError(MCPError):
    """Raised when JSON-RPC or tool parameters fail validation."""
    pass
