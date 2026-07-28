"""Dashboard summary endpoint — GET /api/v1/dashboard/summary.

Reads deterministically from MemoryStorage and ToolRegistry.
No LLM calls. No fake data.
"""

from pathlib import Path
from fastapi import APIRouter
from app.api.schemas import DashboardSummaryResponse
from app.memory.storage import MemoryStorage
from app.mcp.registry import ToolRegistry
from app.mcp.session import SessionManager

router = APIRouter()

# Shared storage and MCP instances — stateless reads
_storage = MemoryStorage()
_registry = ToolRegistry()
_sessions = SessionManager()


@router.get("/dashboard/summary", response_model=DashboardSummaryResponse)
async def dashboard_summary() -> DashboardSummaryResponse:
    """Return dashboard statistics from Engineering Memory and MCP Platform."""
    mem = _storage.memory
    storage_path = str(_storage.file_path.resolve())
    storage_exists = _storage.file_path.exists()

    return DashboardSummaryResponse(
        # Engineering Memory
        total_projects=len(mem.projects),
        total_patterns=len(mem.patterns),
        total_lessons=len(mem.lessons_learned),
        # Knowledge Graph
        total_nodes=len(mem.graph.nodes),
        total_edges=len(mem.graph.edges),
        # MCP Platform
        mcp_tools_registered=len(_registry.list_tools()),
        mcp_sessions_active=len(_sessions.list_sessions()),
        # Storage metadata
        memory_storage_path=storage_path,
        memory_storage_exists=storage_exists,
    )
