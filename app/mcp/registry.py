"""ToolRegistry defining and registering available MCP tools and JSON schemas."""

from typing import Dict, List, Any, Optional
from loguru import logger

from app.mcp.models import MCPTool
from app.mcp.exceptions import ToolExecutionError


class ToolRegistry:
    """Registry managing available MCP tool definitions, input schemas, and capability mappings."""

    def __init__(self) -> None:
        """Initialize ToolRegistry and register default tools."""
        self._tools: Dict[str, MCPTool] = {}
        self._register_default_tools()

    def _register_default_tools(self) -> None:
        """Register default 10 MCP tools mapping to Halo capabilities."""
        tools = [
            MCPTool(
                name="analyze_project",
                description="Analyze a software project idea and output structured ProjectContext & readiness decision.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "idea": {"type": "string", "description": "Software project prompt or idea description."},
                        "session_id": {"type": "string", "description": "Optional session ID for session state tracking."},
                    },
                    "required": ["idea"],
                },
            ),
            MCPTool(
                name="plan_architecture",
                description="Generate system architecture plan, subsystem boundaries, and quality attributes from ProjectContext.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string", "description": "Active session ID containing validated ProjectContext."},
                        "force": {"type": "boolean", "description": "Bypass readiness gate check if true."},
                    },
                },
            ),
            MCPTool(
                name="make_architecture_decisions",
                description="Evaluate architectural trade-offs and generate explicit Architecture Decision Records (ADRs).",
                input_schema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string", "description": "Active session ID containing validated ArchitecturalPlan."},
                        "force": {"type": "boolean", "description": "Bypass readiness gate check if true."},
                    },
                },
            ),
            MCPTool(
                name="select_technology",
                description="Recommend concrete production technologies (TDRs) and construct stack compatibility matrix.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string", "description": "Active session ID containing ArchitectureDecisionSet."},
                        "force": {"type": "boolean", "description": "Bypass readiness gate check if true."},
                    },
                },
            ),
            MCPTool(
                name="generate_blueprint",
                description="Synthesize validated artifacts into a single source of truth engineering specification (ProjectBlueprint).",
                input_schema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string", "description": "Active session ID containing all previous artifacts."},
                        "force": {"type": "boolean", "description": "Bypass readiness gate check if true."},
                    },
                },
            ),
            MCPTool(
                name="review_blueprint",
                description="Perform a senior architect design review over the completed ProjectBlueprint and upstream artifacts.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string", "description": "Active session ID containing ProjectBlueprint."},
                        "force": {"type": "boolean", "description": "Bypass readiness gate check if true."},
                    },
                },
            ),
            MCPTool(
                name="update_memory",
                description="Ingest validated engineering artifacts into Persistent Memory and Knowledge Graph.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "session_id": {"type": "string", "description": "Active session ID containing all completed artifacts."},
                        "force": {"type": "boolean", "description": "Bypass readiness gate check if true."},
                    },
                },
            ),
            MCPTool(
                name="query_memory",
                description="Query persistent engineering memory and knowledge graph safely (read-only).",
                input_schema={
                    "type": "object",
                    "properties": {
                        "query_type": {"type": "string", "description": "Query category e.g. decision, technology, risk, pattern, project, lesson."},
                        "query_param": {"type": "string", "description": "Optional search term parameter."},
                    },
                    "required": ["query_type"],
                },
            ),
            MCPTool(
                name="find_patterns",
                description="Find reusable architectural patterns matching a domain query.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "domain": {"type": "string", "description": "Domain keyword e.g. Transcoding, Architecture, Security."},
                    },
                },
            ),
            MCPTool(
                name="find_related_projects",
                description="Find project titles using a specific technology.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "technology_name": {"type": "string", "description": "Target technology name e.g. FastAPI, PostgreSQL."},
                    },
                    "required": ["technology_name"],
                },
            ),
        ]

        for t in tools:
            self.register_tool(t)

    def register_tool(self, tool: MCPTool) -> None:
        """Register a new MCPTool definition."""
        self._tools[tool.name] = tool
        logger.debug(f"Registered MCP tool: '{tool.name}'")

    def get_tool(self, name: str) -> Optional[MCPTool]:
        """Fetch MCPTool schema by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[MCPTool]:
        """List all registered MCP tools."""
        return list(self._tools.values())
