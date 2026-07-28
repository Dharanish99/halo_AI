"""Transport-agnostic Capability Engine decoupling Halo Core engines from transport layers (CLI, MCP, REST, GUI)."""

import time
from typing import Optional, Dict, Any, List
from loguru import logger

from app.intelligence import ModelRouter
from app.understanding import ProjectAnalyzer, ReadinessStatus
from app.planning import ArchitecturePlanner
from app.decisions import ArchitectureDecisionEngine
from app.technology import TechnologySelectionEngine
from app.blueprint import BlueprintGenerationEngine
from app.reflection import ReflectionEngine
from app.memory import MemoryEngine, MemoryStorage
from app.capabilities.models import CapabilityResponse


class HaloCapabilityEngine:
    """Unified capability facade exposing Core Halo capabilities cleanly across transport boundaries."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        analyzer: Optional[ProjectAnalyzer] = None,
        planner: Optional[ArchitecturePlanner] = None,
        decision_engine: Optional[ArchitectureDecisionEngine] = None,
        tech_engine: Optional[TechnologySelectionEngine] = None,
        blueprint_engine: Optional[BlueprintGenerationEngine] = None,
        reflection_engine: Optional[ReflectionEngine] = None,
        memory_engine: Optional[MemoryEngine] = None,
    ) -> None:
        """Initialize HaloCapabilityEngine with router and engines."""
        self.router = router or ModelRouter()
        self.analyzer = analyzer or ProjectAnalyzer(router=self.router)
        self.planner = planner or ArchitecturePlanner(router=self.router)
        self.decision_engine = decision_engine or ArchitectureDecisionEngine(router=self.router)
        self.tech_engine = tech_engine or TechnologySelectionEngine(router=self.router)
        self.blueprint_engine = blueprint_engine or BlueprintGenerationEngine(router=self.router)
        self.reflection_engine = reflection_engine or ReflectionEngine(router=self.router)
        self.memory_engine = memory_engine or MemoryEngine(router=self.router)
        logger.debug("Initialized HaloCapabilityEngine facade.")

    def analyze_project(self, idea: str, session_id: str = "") -> CapabilityResponse:
        """Capability: Analyze project idea and generate ProjectContext."""
        start_time = time.perf_counter()
        result = self.analyzer.analyze(idea)
        duration = time.perf_counter() - start_time

        prov = {
            "analysis_id": result.metadata.analysis_id,
            "created_at": result.metadata.created_at,
            "schema_version": result.metadata.schema_version,
            "readiness": result.readiness.value,
        }

        return CapabilityResponse(
            capability_name="analyze_project",
            status="SUCCESS" if result.readiness == ReadinessStatus.READY else "NEEDS_CLARIFICATION",
            session_id=session_id,
            result_data=result.context.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def plan_architecture(self, context_dict: Dict[str, Any], force: bool = False, session_id: str = "") -> CapabilityResponse:
        """Capability: Plan architecture from ProjectContext dictionary."""
        start_time = time.perf_counter()
        from app.understanding.models import ProjectContext
        context = ProjectContext.model_validate(context_dict)

        result = self.planner.plan(context=context, force=force)
        duration = time.perf_counter() - start_time

        prov = {
            "analysis_id": result.metadata.analysis_id,
            "plan_id": result.metadata.plan_id,
            "plan_version": result.metadata.plan_version,
        }

        return CapabilityResponse(
            capability_name="plan_architecture",
            status="SUCCESS",
            session_id=session_id,
            result_data=result.plan.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def make_architecture_decisions(self, plan_dict: Dict[str, Any], force: bool = False, session_id: str = "") -> CapabilityResponse:
        """Capability: Generate ADRs from ArchitecturalPlan dictionary."""
        start_time = time.perf_counter()
        from app.planning.models import ArchitecturalPlan
        plan = ArchitecturalPlan.model_validate(plan_dict)

        result = self.decision_engine.decide(plan=plan, force=force)
        duration = time.perf_counter() - start_time

        prov = {
            "decision_set_id": result.metadata.decision_id,
            "plan_id": result.metadata.plan_id,
            "analysis_id": result.metadata.analysis_id,
        }

        return CapabilityResponse(
            capability_name="make_architecture_decisions",
            status="SUCCESS",
            session_id=session_id,
            result_data=result.decision_set.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def select_technologies(self, decision_set_dict: Dict[str, Any], force: bool = False, session_id: str = "") -> CapabilityResponse:
        """Capability: Select concrete technologies from ArchitectureDecisionSet dictionary."""
        start_time = time.perf_counter()
        from app.decisions.models import ArchitectureDecisionSet
        dec_set = ArchitectureDecisionSet.model_validate(decision_set_dict)

        result = self.tech_engine.select_technologies(decision_set=dec_set, force=force)
        duration = time.perf_counter() - start_time

        prov = {
            "technology_set_id": result.metadata.tdr_id,
            "decision_set_id": result.metadata.decision_set_id,
            "plan_id": result.metadata.plan_id,
        }

        return CapabilityResponse(
            capability_name="select_technology",
            status="SUCCESS",
            session_id=session_id,
            result_data=result.tech_set.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def generate_blueprint(
        self,
        context_dict: Dict[str, Any],
        plan_dict: Dict[str, Any],
        decision_set_dict: Dict[str, Any],
        tech_set_dict: Dict[str, Any],
        force: bool = False,
        session_id: str = "",
    ) -> CapabilityResponse:
        """Capability: Synthesize ProjectBlueprint from validated artifact dictionaries."""
        start_time = time.perf_counter()
        from app.understanding.models import ProjectContext
        from app.planning.models import ArchitecturalPlan
        from app.decisions.models import ArchitectureDecisionSet
        from app.technology.models import TechnologyDecisionSet

        ctx = ProjectContext.model_validate(context_dict)
        plan = ArchitecturalPlan.model_validate(plan_dict)
        dec_set = ArchitectureDecisionSet.model_validate(decision_set_dict)
        tech_set = TechnologyDecisionSet.model_validate(tech_set_dict)

        result = self.blueprint_engine.generate_blueprint(
            context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, force=force
        )
        duration = time.perf_counter() - start_time

        prov = {
            "blueprint_id": result.metadata.blueprint_id,
            "analysis_id": result.metadata.analysis_id,
            "plan_id": result.metadata.plan_id,
            "decision_set_id": result.metadata.decision_set_id,
            "technology_set_id": result.metadata.technology_set_id,
            "markdown_path": result.markdown_export_path,
            "json_path": result.json_export_path,
        }

        return CapabilityResponse(
            capability_name="generate_blueprint",
            status="SUCCESS",
            session_id=session_id,
            result_data=result.blueprint.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def review_blueprint(
        self,
        context_dict: Dict[str, Any],
        plan_dict: Dict[str, Any],
        decision_set_dict: Dict[str, Any],
        tech_set_dict: Dict[str, Any],
        blueprint_dict: Dict[str, Any],
        force: bool = False,
        session_id: str = "",
    ) -> CapabilityResponse:
        """Capability: Perform design reflection review over all validated artifacts."""
        start_time = time.perf_counter()
        from app.understanding.models import ProjectContext
        from app.planning.models import ArchitecturalPlan
        from app.decisions.models import ArchitectureDecisionSet
        from app.technology.models import TechnologyDecisionSet
        from app.blueprint.models import ProjectBlueprint

        ctx = ProjectContext.model_validate(context_dict)
        plan = ArchitecturalPlan.model_validate(plan_dict)
        dec_set = ArchitectureDecisionSet.model_validate(decision_set_dict)
        tech_set = TechnologyDecisionSet.model_validate(tech_set_dict)
        bp = ProjectBlueprint.model_validate(blueprint_dict)

        result = self.reflection_engine.reflect(
            context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, blueprint=bp, force=force
        )
        duration = time.perf_counter() - start_time

        prov = {
            "report_id": result.metadata.report_id,
            "blueprint_id": result.metadata.blueprint_id,
            "quality_score": result.overall_quality_score,
        }

        return CapabilityResponse(
            capability_name="review_blueprint",
            status="SUCCESS",
            session_id=session_id,
            result_data=result.report.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def update_memory(
        self,
        context_dict: Dict[str, Any],
        plan_dict: Dict[str, Any],
        decision_set_dict: Dict[str, Any],
        tech_set_dict: Dict[str, Any],
        blueprint_dict: Dict[str, Any],
        report_dict: Dict[str, Any],
        force: bool = False,
        session_id: str = "",
    ) -> CapabilityResponse:
        """Capability: Ingest validated artifacts into Persistent Engineering Memory & Knowledge Graph."""
        start_time = time.perf_counter()
        from app.understanding.models import ProjectContext
        from app.planning.models import ArchitecturalPlan
        from app.decisions.models import ArchitectureDecisionSet
        from app.technology.models import TechnologyDecisionSet
        from app.blueprint.models import ProjectBlueprint
        from app.reflection.models import ReflectionReport

        ctx = ProjectContext.model_validate(context_dict)
        plan = ArchitecturalPlan.model_validate(plan_dict)
        dec_set = ArchitectureDecisionSet.model_validate(decision_set_dict)
        tech_set = TechnologyDecisionSet.model_validate(tech_set_dict)
        bp = ProjectBlueprint.model_validate(blueprint_dict)
        rep = ReflectionReport.model_validate(report_dict)

        result = self.memory_engine.store_project_memory(
            context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, blueprint=bp, reflection_report=rep, force=force
        )
        duration = time.perf_counter() - start_time

        prov = {
            "report_id": result.update_report.report_id,
            "storage_path": result.update_report.storage_path,
            "nodes_added": result.update_report.new_nodes_count,
            "edges_added": result.update_report.new_edges_count,
        }

        return CapabilityResponse(
            capability_name="update_memory",
            status="SUCCESS",
            session_id=session_id,
            result_data=result.update_report.model_dump(),
            provenance=prov,
            execution_duration_seconds=duration,
        )

    def query_memory(self, query_type: str, query_param: str = "") -> CapabilityResponse:
        """Capability: Query persistent memory and knowledge graph safely (read-only)."""
        start_time = time.perf_counter()
        storage = self.memory_engine.storage
        query_type_lower = query_type.strip().lower()

        results: Any = []
        if "decision" in query_type_lower:
            results = storage.find_related_decisions(query_param)
        elif "tech" in query_type_lower:
            results = storage.find_technology_combinations(query_param)
        elif "risk" in query_type_lower:
            results = storage.find_previous_risks(query_param)
        elif "pattern" in query_type_lower:
            results = [p.model_dump() for p in storage.find_reusable_patterns(query_param)]
        elif "project" in query_type_lower:
            results = storage.find_projects_using_technology(query_param)
        elif "lesson" in query_type_lower:
            results = storage.find_lessons_learned()
        else:
            results = [p.model_dump() for p in storage.find_reusable_patterns(query_param)]

        duration = time.perf_counter() - start_time

        return CapabilityResponse(
            capability_name="query_memory",
            status="SUCCESS",
            result_data={"query_type": query_type, "query_param": query_param, "results": results, "count": len(results)},
            provenance={"storage_path": str(storage.file_path.resolve())},
            execution_duration_seconds=duration,
        )
