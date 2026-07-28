"""HaloMCPServer handling Model Context Protocol (MCP) JSON-RPC requests, session state, and capability routing."""

import sys
import json
from typing import Dict, Any, Optional
from loguru import logger

from app.capabilities import HaloCapabilityEngine, CapabilityResponse
from app.mcp.models import MCPRequest, MCPResponse, MCPErrorDetail, MCPTool
from app.mcp.session import SessionManager
from app.mcp.registry import ToolRegistry
from app.mcp.exceptions import MCPError, ToolExecutionError, InvalidRequestError


class HaloMCPServer:
    """Model Context Protocol (MCP) Server routing external tool calls to Halo Capability Engine with session tracking."""

    def __init__(
        self,
        capabilities: Optional[HaloCapabilityEngine] = None,
        sessions: Optional[SessionManager] = None,
        registry: Optional[ToolRegistry] = None,
    ) -> None:
        """Initialize HaloMCPServer."""
        self.capabilities = capabilities or HaloCapabilityEngine()
        self.sessions = sessions or SessionManager()
        self.registry = registry or ToolRegistry()
        logger.info("Initialized HaloMCPServer.")

    def handle_raw_request(self, raw_json_str: str) -> str:
        """Parse raw JSON-RPC string and handle request, returning raw JSON response string."""
        try:
            raw_dict = json.loads(raw_json_str)
            request = MCPRequest.model_validate(raw_dict)
            response = self.handle_request(request)
            return response.model_dump_json()
        except json.JSONDecodeError as err:
            logger.error(f"Invalid JSON string received: {err}")
            err_resp = MCPResponse(
                id=None,
                error=MCPErrorDetail(code=-32700, message=f"Parse error: {err}"),
            )
            return err_resp.model_dump_json()
        except Exception as err:
            logger.error(f"Error handling MCP request: {err}")
            err_resp = MCPResponse(
                id=1,
                error=MCPErrorDetail(code=-32603, message=f"Internal error: {err}"),
            )
            return err_resp.model_dump_json()

    def handle_request(self, request: MCPRequest) -> MCPResponse:
        """Route JSON-RPC request to appropriate handler method."""
        method = request.method.strip().lower()

        if method in ("initialize", "mcp/initialize"):
            return self._handle_initialize(request)
        elif method in ("tools/list", "mcp/tools/list"):
            return self._handle_tools_list(request)
        elif method in ("tools/call", "mcp/tools/call"):
            return self._handle_tools_call(request)
        elif method in ("ping", "mcp/ping"):
            return MCPResponse(id=request.id, result={"status": "pong", "server": "Halo AI MCP Server v0.1.0"})
        else:
            return MCPResponse(
                id=request.id,
                error=MCPErrorDetail(code=-32601, message=f"Method not found: '{request.method}'"),
            )

    def _handle_initialize(self, request: MCPRequest) -> MCPResponse:
        """Handle initialize handshake."""
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {"listChanged": False},
                "resources": {},
                "prompts": {},
            },
            "serverInfo": {
                "name": "halo-ai-mcp-server",
                "version": "0.1.0",
            },
        }
        return MCPResponse(id=request.id, result=result)

    def _handle_tools_list(self, request: MCPRequest) -> MCPResponse:
        """Handle tools/list request."""
        tools = self.registry.list_tools()
        tools_payload = [t.model_dump() for t in tools]
        return MCPResponse(id=request.id, result={"tools": tools_payload})

    def _handle_tools_call(self, request: MCPRequest) -> MCPResponse:
        """Handle tools/call request by invoking HaloCapabilityEngine."""
        params = request.params
        name = params.get("name")
        arguments = params.get("arguments", {})

        if not name:
            return MCPResponse(
                id=request.id,
                error=MCPErrorDetail(code=-32602, message="Missing tool name in params"),
            )

        tool = self.registry.get_tool(name)
        if not tool:
            return MCPResponse(
                id=request.id,
                error=MCPErrorDetail(code=-32601, message=f"Unknown tool name: '{name}'"),
            )

        session_id = arguments.get("session_id", "")
        session = self.sessions.get_session(session_id)
        s_id = session.session_id

        try:
            cap_resp = self._execute_tool_capability(name, arguments, s_id, session)
            return MCPResponse(
                id=request.id,
                result={
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(cap_resp.model_dump(), indent=2),
                        }
                    ],
                    "isError": cap_resp.status == "ERROR",
                },
            )
        except Exception as err:
            logger.error(f"Execution error for tool '{name}': {err}")
            return MCPResponse(
                id=request.id,
                error=MCPErrorDetail(code=-32603, message=f"Tool execution failed: {err}"),
            )

    def _execute_tool_capability(
        self,
        tool_name: str,
        args: Dict[str, Any],
        session_id: str,
        session: Any,
    ) -> CapabilityResponse:
        """Map tool name to HaloCapabilityEngine method and update session artifact chain."""
        force = args.get("force", False)

        if tool_name == "analyze_project":
            idea = args.get("idea", "")
            resp = self.capabilities.analyze_project(idea=idea, session_id=session_id)
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "context", resp.result_data, "ANALYZED")
            return resp

        elif tool_name == "plan_architecture":
            ctx = args.get("context") or session.artifacts.get("context")
            if not ctx:
                raise ToolExecutionError("No validated ProjectContext found in session. Execute 'analyze_project' first.")
            resp = self.capabilities.plan_architecture(context_dict=ctx, force=force, session_id=session_id)
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "plan", resp.result_data, "PLANNED")
            return resp

        elif tool_name == "make_architecture_decisions":
            plan = args.get("plan") or session.artifacts.get("plan")
            if not plan:
                raise ToolExecutionError("No validated ArchitecturalPlan found in session. Execute 'plan_architecture' first.")
            resp = self.capabilities.make_architecture_decisions(plan_dict=plan, force=force, session_id=session_id)
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "decision_set", resp.result_data, "DECIDED")
            return resp

        elif tool_name == "select_technology":
            dec_set = args.get("decision_set") or session.artifacts.get("decision_set")
            if not dec_set:
                raise ToolExecutionError("No ArchitectureDecisionSet found in session. Execute 'make_architecture_decisions' first.")
            resp = self.capabilities.select_technologies(decision_set_dict=dec_set, force=force, session_id=session_id)
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "tech_set", resp.result_data, "TECH_SELECTED")
            return resp

        elif tool_name == "generate_blueprint":
            ctx = args.get("context") or session.artifacts.get("context")
            plan = args.get("plan") or session.artifacts.get("plan")
            dec_set = args.get("decision_set") or session.artifacts.get("decision_set")
            tech_set = args.get("tech_set") or session.artifacts.get("tech_set")

            if not (ctx and plan and dec_set and tech_set):
                raise ToolExecutionError("Missing validated artifacts in session chain. Require context, plan, decision_set, tech_set.")
            
            resp = self.capabilities.generate_blueprint(
                context_dict=ctx, plan_dict=plan, decision_set_dict=dec_set, tech_set_dict=tech_set, force=force, session_id=session_id
            )
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "blueprint", resp.result_data, "BLUEPRINTED")
            return resp

        elif tool_name == "review_blueprint":
            ctx = args.get("context") or session.artifacts.get("context")
            plan = args.get("plan") or session.artifacts.get("plan")
            dec_set = args.get("decision_set") or session.artifacts.get("decision_set")
            tech_set = args.get("tech_set") or session.artifacts.get("tech_set")
            bp = args.get("blueprint") or session.artifacts.get("blueprint")

            if not (ctx and plan and dec_set and tech_set and bp):
                raise ToolExecutionError("Missing ProjectBlueprint in session. Execute 'generate_blueprint' first.")

            resp = self.capabilities.review_blueprint(
                context_dict=ctx, plan_dict=plan, decision_set_dict=dec_set, tech_set_dict=tech_set, blueprint_dict=bp, force=force, session_id=session_id
            )
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "reflection_report", resp.result_data, "REFLECTED")
            return resp

        elif tool_name == "update_memory":
            ctx = args.get("context") or session.artifacts.get("context")
            plan = args.get("plan") or session.artifacts.get("plan")
            dec_set = args.get("decision_set") or session.artifacts.get("decision_set")
            tech_set = args.get("tech_set") or session.artifacts.get("tech_set")
            bp = args.get("blueprint") or session.artifacts.get("blueprint")
            rep = args.get("reflection_report") or session.artifacts.get("reflection_report")

            if not (ctx and plan and dec_set and tech_set and bp and rep):
                raise ToolExecutionError("Missing ReflectionReport in session. Execute 'review_blueprint' first.")

            resp = self.capabilities.update_memory(
                context_dict=ctx, plan_dict=plan, decision_set_dict=dec_set, tech_set_dict=tech_set, blueprint_dict=bp, report_dict=rep, force=force, session_id=session_id
            )
            if resp.status == "SUCCESS":
                self.sessions.update_session_artifact(session_id, "memory_update", resp.result_data, "MEMORIZED")
            return resp

        elif tool_name == "query_memory":
            q_type = args.get("query_type", "pattern")
            q_param = args.get("query_param", "")
            return self.capabilities.query_memory(query_type=q_type, query_param=q_param)

        elif tool_name == "find_patterns":
            domain = args.get("domain", "")
            return self.capabilities.query_memory(query_type="pattern", query_param=domain)

        elif tool_name == "find_related_projects":
            tech = args.get("technology_name", "")
            return self.capabilities.query_memory(query_type="project", query_param=tech)

        else:
            raise ToolExecutionError(f"Unhandled tool capability: '{tool_name}'")

    def run_stdio_loop() -> None:
        """Run stdio JSON-RPC server loop reading stdin and writing to stdout."""
        logger.info("Starting Halo MCP Server stdio loop...")
        for line in sys.stdin:
            line_str = line.strip()
            if not line_str:
                continue
            response_json = self.handle_raw_request(line_str)
            sys.stdout.write(response_json + "\n")
            sys.stdout.flush()
