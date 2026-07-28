"""Project persistence and workspace manager."""

import json
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
from loguru import logger

from app.projects.models import (
    Project,
    ProjectStatus,
    EngineeringGoal,
    ProjectIteration,
    ProjectWorkspaceSummary,
)

STORAGE_DIR = Path("data")
PROJECTS_FILE = STORAGE_DIR / "projects.json"


class ProjectManager:
    """Thread-safe manager handling Project entities, iterations, and workspace states."""

    def __init__(self, file_path: Optional[Path] = None) -> None:
        self.file_path = file_path or PROJECTS_FILE
        self._projects: Dict[str, Project] = {}
        self._lock = threading.Lock()
        self._load_from_disk()

        # Seed sample project if completely empty
        if not self._projects:
            self._seed_sample_project()

    def _load_from_disk(self) -> None:
        if not self.file_path.exists():
            return
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                raw_list = json.load(f)
                for raw_p in raw_list:
                    p = Project.model_validate(raw_p)
                    self._projects[p.project_id] = p
            logger.info(f"Loaded {len(self._projects)} projects from {self.file_path}")
        except Exception as err:
            logger.error(f"Failed to load projects from disk: {err}")

    def _save_to_disk(self) -> None:
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            raw_list = [p.model_dump() for p in self._projects.values()]
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(raw_list, f, indent=2)
        except Exception as err:
            logger.error(f"Failed to save projects to disk: {err}")

    def _seed_sample_project(self) -> None:
        goal = EngineeringGoal(
            name="AI Interview Assistant",
            domain="AI / HR Tech",
            description="Platform for conducting automated candidate screening interviews with real-time feedback.",
            target_users=["Technical Recruiters", "Job Candidates"],
            expected_scale="High (50k DAU)",
            latency_sla="Sub-50ms",
            security_requirements=["SOC2 Type II", "GDPR Compliance"],
            deployment_preference="Cloud-Native Kubernetes",
            offline_support=False,
        )

        sample_p = Project(
            project_id="proj-sample-001",
            name="AI Interview Assistant",
            domain="AI / HR Tech",
            description="Platform for conducting automated candidate screening interviews with real-time feedback.",
            goal=goal,
            status=ProjectStatus.BLUEPRINT_GENERATED,
            current_stage="complete",
            completion_percentage=100.0,
            reflection_status="Completed",
            reflection_score=0.94,
            memory_status="Ingested",
            artifacts_count=6,
            current_iteration_number=1,
            iterations=[
                ProjectIteration(
                    iteration_id="iter-sample-001",
                    iteration_number=1,
                    run_id="run-sample-001",
                    prompt_idea="Build an AI Interview Assistant for automated candidate screening.",
                    status="complete",
                    total_duration_seconds=14.2,
                    summary="Full 7-stage architectural synthesis completed with 3 ADRs, 3 TDRs, and 1 Blueprint.",
                )
            ],
        )

        self._projects[sample_p.project_id] = sample_p
        self._save_to_disk()

    def list_projects(self) -> List[Project]:
        """List all engineering projects ordered by last updated timestamp."""
        with self._lock:
            return sorted(
                list(self._projects.values()),
                key=lambda p: p.updated_at,
                reverse=True,
            )

    def get_project(self, project_id: str) -> Optional[Project]:
        """Get project by project_id."""
        with self._lock:
            return self._projects.get(project_id)

    def create_project(self, goal: EngineeringGoal) -> Project:
        """Create a new engineering project from structured ideation wizard."""
        with self._lock:
            p = Project(
                name=goal.name,
                domain=goal.domain,
                description=goal.description,
                goal=goal,
                status=ProjectStatus.IDEATION,
                current_stage="analyze",
                completion_percentage=10.0,
            )
            self._projects[p.project_id] = p
            self._save_to_disk()
            logger.info(f"Created project '{p.name}' ({p.project_id})")
            return p

    def add_iteration(self, project_id: str, run_id: str, prompt_idea: str, stage_results: Dict[str, Any], duration: float) -> Optional[ProjectIteration]:
        """Record a completed pipeline iteration for a project."""
        with self._lock:
            p = self._projects.get(project_id)
            if not p:
                return None

            iter_num = len(p.iterations) + 1
            iteration = ProjectIteration(
                iteration_number=iter_num,
                run_id=run_id,
                prompt_idea=prompt_idea,
                status="complete",
                total_duration_seconds=duration,
                artifacts=stage_results,
                summary=f"Iteration {iter_num} finished in {duration:.1f}s across 7 stages.",
            )

            p.iterations.append(iteration)
            p.current_iteration_number = iter_num
            p.status = ProjectStatus.BLUEPRINT_GENERATED
            p.current_stage = "complete"
            p.completion_percentage = 100.0
            p.artifacts_count = len(stage_results)
            p.reflection_status = "Completed"
            if "reflect" in stage_results:
                reflect_data = stage_results["reflect"]
                if isinstance(reflect_data, dict):
                    p.reflection_score = reflect_data.get("overall_score", 0.92)
            p.memory_status = "Ingested"
            p.updated_at = datetime.now(timezone.utc).isoformat()

            self._save_to_disk()
            return iteration

    def get_workspace_summary(self, project_id: str) -> Optional[ProjectWorkspaceSummary]:
        """Generate workspace overview summary for a project."""
        p = self.get_project(project_id)
        if not p:
            return None

        latest_iter = p.iterations[-1] if p.iterations else None
        artifacts = latest_iter.artifacts if latest_iter else {}

        # Extract architecture plan summary if present
        plan_summary = artifacts.get("plan")
        tech_summary = artifacts.get("technology", {}).get("recommendations", []) if "technology" in artifacts else []
        dec_summary = artifacts.get("decisions", {}).get("decisions", []) if "decisions" in artifacts else []
        blueprint_summary = artifacts.get("blueprint")
        reflection_summary = artifacts.get("reflect")

        recent_activity = [
            {
                "timestamp": iter_item.created_at,
                "title": f"Executed Iteration {iter_item.iteration_number}",
                "description": iter_item.summary,
            }
            for iter_item in reversed(p.iterations)
        ]

        return ProjectWorkspaceSummary(
            project=p,
            latest_iteration=latest_iter,
            architecture_overview=plan_summary,
            technology_stack=tech_summary,
            decisions_summary=dec_summary,
            blueprint_summary=blueprint_summary,
            reflection_summary=reflection_summary,
            recent_activity=recent_activity,
        )
