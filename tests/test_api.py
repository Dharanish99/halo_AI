"""Unit tests for Halo Studio REST API endpoints (health, dashboard, pipeline)."""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.api.server import app
from app.capabilities.models import CapabilityResponse

client = TestClient(app)


def test_api_health_endpoint():
    """Test GET /api/v1/health endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "provider" in data
    assert "model_count" in data


def test_api_dashboard_summary_endpoint():
    """Test GET /api/v1/dashboard/summary endpoint."""
    response = client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_projects" in data
    assert "total_nodes" in data
    assert "total_patterns" in data
    assert "total_lessons" in data
    assert "mcp_tools_registered" in data
    assert data["mcp_tools_registered"] >= 10


def test_api_pipeline_run_validation():
    """Test POST /api/v1/pipeline/run validation error for short idea."""
    response = client.post("/api/v1/pipeline/run", json={"idea": "short"})
    assert response.status_code == 422  # Unprocessable Entity (min_length=10)


@patch("app.api.routes.pipeline._engine")
def test_api_pipeline_start_and_get(mock_engine):
    """Test starting pipeline run and querying run status."""
    mock_resp = CapabilityResponse(
        capability_name="analyze_project",
        status="SUCCESS",
        result_data={"title": "Test App", "domain": "Web", "functional_requirements": []},
        provenance={"analysis_id": "test-123"},
    )
    mock_engine.analyze_project.return_value = mock_resp
    mock_engine.plan_architecture.return_value = mock_resp
    mock_engine.make_architecture_decisions.return_value = mock_resp
    mock_engine.select_technologies.return_value = mock_resp
    mock_engine.generate_blueprint.return_value = mock_resp
    mock_engine.review_blueprint.return_value = mock_resp
    mock_engine.update_memory.return_value = mock_resp

    # 1. Start pipeline run
    response = client.post(
        "/api/v1/pipeline/run",
        json={"idea": "Build a real-time collaborative code editor with WebSockets."},
    )
    assert response.status_code == 202
    data = response.json()
    assert "run_id" in data
    run_id = data["run_id"]

    # 2. Get pipeline run state
    state_resp = client.get(f"/api/v1/pipeline/{run_id}")
    assert state_resp.status_code == 200
    state_data = state_resp.json()
    assert state_data["run_id"] == run_id
    assert state_data["status"] in ("pending", "running", "complete")

    # 3. List pipeline runs
    list_resp = client.get("/api/v1/pipeline")
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert len(list_data) >= 1
    assert any(r["run_id"] == run_id for r in list_data)


def test_api_list_and_get_decisions():
    """Test GET /api/v1/decisions and GET /api/v1/decisions/{adr_id} endpoints."""
    # List decisions
    response = client.get("/api/v1/decisions")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # Filter decisions by priority
    crit_resp = client.get("/api/v1/decisions?priority=CRITICAL")
    assert crit_resp.status_code == 200
    crit_data = crit_resp.json()
    assert all(d["priority"] == "CRITICAL" for d in crit_data)

    # Get specific decision by ID
    adr = data[0]
    adr_id = adr["metadata"]["decision_id"]
    single_resp = client.get(f"/api/v1/decisions/{adr_id}")
    assert single_resp.status_code == 200
    single_data = single_resp.json()
    assert single_data["title"] == adr["title"]


def test_api_list_and_get_technology():
    """Test GET /api/v1/technology and GET /api/v1/technology/{tdr_id} endpoints."""
    response = client.get("/api/v1/technology")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # Filter by category
    db_resp = client.get("/api/v1/technology?category=DATABASE")
    assert db_resp.status_code == 200
    db_data = db_resp.json()
    assert all(d["category"] == "DATABASE" for d in db_data)

    # Fetch single TDR by ID
    tdr = data[0]
    tdr_id = tdr["metadata"]["tdr_id"]
    single_resp = client.get(f"/api/v1/technology/{tdr_id}")
    assert single_resp.status_code == 200
    single_data = single_resp.json()
    assert single_data["recommendation"]["recommended_name"] == tdr["recommendation"]["recommended_name"]


def test_api_get_and_export_blueprint():
    """Test GET /api/v1/blueprint and GET /api/v1/blueprint/export/markdown endpoints."""
    # Get JSON blueprint
    response = client.get("/api/v1/blueprint")
    assert response.status_code == 200
    data = response.json()
    assert "sections" in data
    assert len(data["sections"]) >= 1

    # Export Markdown blueprint
    export_resp = client.get("/api/v1/blueprint/export/markdown")
    assert export_resp.status_code == 200
    assert "text/markdown" in export_resp.headers["content-type"]
    assert "# Project Implementation Blueprint" in export_resp.text


def test_api_memory_endpoints():
    """Test GET /api/v1/memory and GET /api/v1/memory/graph endpoints."""
    mem_resp = client.get("/api/v1/memory")
    assert mem_resp.status_code == 200
    mem_data = mem_resp.json()
    assert "counts" in mem_data
    assert "patterns" in mem_data

    graph_resp = client.get("/api/v1/memory/graph")
    assert graph_resp.status_code == 200
    graph_data = graph_resp.json()
    assert "nodes" in graph_data
    assert "edges" in graph_data


def test_api_mcp_endpoints():
    """Test GET /api/v1/mcp and GET /api/v1/mcp/tools endpoints."""
    status_resp = client.get("/api/v1/mcp")
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    assert status_data["status"] == "Ready"
    assert status_data["tools_registered_count"] >= 10

    tools_resp = client.get("/api/v1/mcp/tools")
    assert tools_resp.status_code == 200
    tools_data = tools_resp.json()
    assert len(tools_data) >= 10
    assert any(t["name"] == "analyze_project" for t in tools_data)




