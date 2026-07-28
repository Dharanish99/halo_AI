"""Unit test suite for MCP Ecosystem & Capability Layer."""

import pytest
import json
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.capabilities import HaloCapabilityEngine, CapabilityResponse
from app.mcp.models import (
    MCPRequest,
    MCPResponse,
    MCPTool,
    SessionDescriptor,
)
from app.mcp.session import SessionManager
from app.mcp.registry import ToolRegistry
from app.mcp.server import HaloMCPServer
from app.mcp.exceptions import ToolExecutionError


# --- SessionManager Tests ---

def test_session_manager_isolation_and_artifacts():
    """Test SessionManager creating sessions, updating artifact chain, and isolating state."""
    sessions = SessionManager()

    s1 = sessions.create_session(project_id="Project Alpha")
    s2 = sessions.create_session(project_id="Project Beta")

    assert s1.session_id != s2.session_id
    assert s1.project_id == "Project Alpha"
    assert s2.project_id == "Project Beta"

    sessions.update_session_artifact(s1.session_id, "context", {"title": "Project Alpha"}, "ANALYZED")
    fetched_s1 = sessions.get_session(s1.session_id)
    fetched_s2 = sessions.get_session(s2.session_id)

    assert fetched_s1.active_stage == "ANALYZED"
    assert "context" in fetched_s1.artifacts
    assert "context" not in fetched_s2.artifacts  # Session isolation check

    closed = sessions.close_session(s1.session_id)
    assert closed is True


# --- ToolRegistry Tests ---

def test_tool_registry_registration_and_lookup():
    """Test ToolRegistry registering tools and fetching schemas."""
    registry = ToolRegistry()
    tools = registry.list_tools()

    assert len(tools) == 10
    tool_names = {t.name for t in tools}
    assert "analyze_project" in tool_names
    assert "generate_blueprint" in tool_names
    assert "query_memory" in tool_names

    tool = registry.get_tool("analyze_project")
    assert tool is not None
    assert tool.name == "analyze_project"
    assert "idea" in tool.input_schema["properties"]


# --- HaloCapabilityEngine Tests ---

@patch("app.intelligence.router.ModelRouter.generate")
def test_halo_capability_engine_analyze_and_query(mock_router_generate):
    """Test HaloCapabilityEngine capability execution."""
    sample_analysis_json = {
        "title": "Interview SaaS",
        "summary": "AI Interview platform",
        "project_type": "Web Application",
        "primary_domain": "Artificial Intelligence",
        "functional_requirements": [{"title": "Recording", "description": "Record responses"}],
        "non_functional_requirements": [],
        "constraints": [],
        "assumptions": [],
        "unknowns": [],
        "target_users": ["Recruiter"],
        "platforms": ["Web"],
        "overall_confidence": 0.95
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_analysis_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=200),
        latency=1.5,
    )
    mock_router_generate.return_value = mock_response

    capabilities = HaloCapabilityEngine()

    # 1. Capability: analyze_project
    resp = capabilities.analyze_project(idea="Build a SaaS AI Interview platform")
    assert isinstance(resp, CapabilityResponse)
    assert resp.status == "SUCCESS"
    assert resp.result_data["title"] == "Interview SaaS"
    assert "analysis_id" in resp.provenance

    # 2. Capability: query_memory
    mem_resp = capabilities.query_memory(query_type="pattern", query_param="Architecture")
    assert isinstance(mem_resp, CapabilityResponse)
    assert mem_resp.status == "SUCCESS"
    assert "results" in mem_resp.result_data


# --- HaloMCPServer JSON-RPC Tests ---

def test_halo_mcp_server_handshake_and_tools_list():
    """Test HaloMCPServer JSON-RPC handshake and tools/list response."""
    server = HaloMCPServer()

    # 1. ping
    req_ping = MCPRequest(id=1, method="ping")
    resp_ping = server.handle_request(req_ping)
    assert resp_ping.result["status"] == "pong"

    # 2. initialize
    req_init = MCPRequest(id=2, method="initialize")
    resp_init = server.handle_request(req_init)
    assert resp_init.result["serverInfo"]["name"] == "halo-ai-mcp-server"

    # 3. tools/list
    req_tools = MCPRequest(id=3, method="tools/list")
    resp_tools = server.handle_request(req_tools)
    assert len(resp_tools.result["tools"]) == 10


@patch("app.intelligence.router.ModelRouter.generate")
def test_halo_mcp_server_tools_call_execution(mock_router_generate):
    """Test HaloMCPServer processing tools/call requests over raw JSON string."""
    sample_analysis_json = {
        "title": "Interview SaaS Platform",
        "summary": "AI Interview Assistant",
        "project_type": "SaaS Platform",
        "primary_domain": "Artificial Intelligence",
        "functional_requirements": [{"title": "Video Recording", "description": "Record responses"}],
        "non_functional_requirements": [],
        "constraints": [],
        "assumptions": [],
        "unknowns": [],
        "target_users": ["Recruiters"],
        "platforms": ["Web"],
        "overall_confidence": 0.95
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_analysis_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=250),
        latency=1.8,
    )
    mock_router_generate.return_value = mock_response

    server = HaloMCPServer()

    json_call = json.dumps({
        "jsonrpc": "2.0",
        "id": 10,
        "method": "tools/call",
        "params": {
            "name": "analyze_project",
            "arguments": {
                "idea": "Build a SaaS AI Interview platform",
                "session_id": "test-sess-001"
            }
        }
    })

    raw_response = server.handle_raw_request(json_call)
    parsed = json.loads(raw_response)

    assert parsed["id"] == 10
    assert "result" in parsed
    assert parsed["result"]["isError"] is False
    content_text = parsed["result"]["content"][0]["text"]
    parsed_cap = json.loads(content_text)
    assert parsed_cap["capability_name"] == "analyze_project"
    assert parsed_cap["result_data"]["title"] == "Interview SaaS Platform"
