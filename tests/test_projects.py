"""Unit tests for Project Manager and Project REST API endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.api.server import app
from app.projects.models import EngineeringGoal
from app.projects.manager import ProjectManager

client = TestClient(app)


def test_project_manager_creation():
    """Test creating a project via ProjectManager."""
    pm = ProjectManager()
    goal = EngineeringGoal(
        name="Test SaaS Platform",
        domain="SaaS",
        description="Multi-tenant subscription platform",
    )
    p = pm.create_project(goal)
    assert p.name == "Test SaaS Platform"
    assert p.project_id is not None
    assert pm.get_project(p.project_id) is not None


def test_api_projects_list_and_create():
    """Test GET /api/v1/projects and POST /api/v1/projects endpoints."""
    # List projects
    list_resp = client.get("/api/v1/projects")
    assert list_resp.status_code == 200
    projects = list_resp.json()
    assert isinstance(projects, list)
    assert len(projects) >= 1

    # Create project via API
    payload = {
        "name": "Robotics Fleet Controller",
        "domain": "Robotics",
        "description": "Real-time telemetry and task dispatch for autonomous fleets.",
        "target_users": ["Fleet Ops"],
        "expected_scale": "5,000 Robots",
        "latency_sla": "Sub-10ms",
        "security_requirements": ["mTLS"],
        "deployment_preference": "Edge Kubernetes",
        "offline_support": True,
    }
    create_resp = client.post("/api/v1/projects", json=payload)
    assert create_resp.status_code == 201
    created_data = create_resp.json()
    assert created_data["name"] == "Robotics Fleet Controller"
    project_id = created_data["project_id"]

    # Get workspace summary
    ws_resp = client.get(f"/api/v1/projects/{project_id}")
    assert ws_resp.status_code == 200
    ws_data = ws_resp.json()
    assert ws_data["project"]["name"] == "Robotics Fleet Controller"
