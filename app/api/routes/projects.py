"""Projects REST routes.

GET /api/v1/projects                     — List all engineering projects.
POST /api/v1/projects                    — Create project via ideation wizard.
GET /api/v1/projects/{project_id}        — Fetch project details & workspace summary.
GET /api/v1/projects/{project_id}/iterations — List project iterations.
POST /api/v1/projects/{project_id}/run    — Run engineering pipeline for this project.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from app.projects.models import (
    Project,
    EngineeringGoal,
    ProjectIteration,
    ProjectWorkspaceSummary,
)
from app.projects.manager import ProjectManager

router = APIRouter()
_project_manager = ProjectManager()


@router.get("/projects", response_model=List[Dict[str, Any]])
async def list_projects() -> List[Dict[str, Any]]:
    """List all engineering projects."""
    projects = _project_manager.list_projects()
    return [p.model_dump() for p in projects]


@router.post("/projects", response_model=Dict[str, Any], status_code=201)
async def create_project(goal: EngineeringGoal) -> Dict[str, Any]:
    """Create a new engineering project from structured ideation wizard."""
    project = _project_manager.create_project(goal)
    return project.model_dump()


@router.get("/projects/{project_id}", response_model=Dict[str, Any])
async def get_project_workspace(project_id: str) -> Dict[str, Any]:
    """Fetch project details and complete workspace overview summary."""
    summary = _project_manager.get_workspace_summary(project_id)
    if not summary:
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")
    return summary.model_dump()


@router.get("/projects/{project_id}/iterations", response_model=List[Dict[str, Any]])
async def list_project_iterations(project_id: str) -> List[Dict[str, Any]]:
    """List all engineering iterations for a project."""
    project = _project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")
    return [i.model_dump() for i in project.iterations]


@router.get("/projects/{project_id}/compare", response_model=Dict[str, Any])
async def compare_project_iterations(
    project_id: str,
    iter_a: int = Query(1, description="First iteration number to compare"),
    iter_b: int = Query(2, description="Second iteration number to compare"),
) -> Dict[str, Any]:
    """Compare two engineering iterations side-by-side."""
    project = _project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")

    iteration_a = next((i for i in project.iterations if i.iteration_number == iter_a), None)
    iteration_b = next((i for i in project.iterations if i.iteration_number == iter_b), None)

    return {
        "project_id": project_id,
        "project_name": project.name,
        "iteration_a": iteration_a.model_dump() if iteration_a else None,
        "iteration_b": iteration_b.model_dump() if iteration_b else None,
    }
