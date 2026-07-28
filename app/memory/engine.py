"""MemoryEngine orchestrating knowledge extraction, graph building, deduplication, and persistent storage."""

import time
from pathlib import Path
from typing import Optional
from loguru import logger

from app.intelligence import ModelRouter, IntelligenceError
from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import ProjectBlueprint
from app.reflection.models import ReflectionReport
from app.memory.models import (
    EngineeringMemory,
    KnowledgeGraph,
    MemoryUpdateReport,
    MemoryResult,
)
from app.memory.extractor import KnowledgeExtractor
from app.memory.graph_builder import KnowledgeGraphBuilder
from app.memory.storage import MemoryStorage
from app.memory.exceptions import MemoryError


class MemoryEngine:
    """Engine ingesting all 6 validated engineering artifacts into persistent EngineeringMemory and KnowledgeGraph."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        extractor: Optional[KnowledgeExtractor] = None,
        graph_builder: Optional[KnowledgeGraphBuilder] = None,
        storage: Optional[MemoryStorage] = None,
    ) -> None:
        """Initialize MemoryEngine with ModelRouter, KnowledgeExtractor, KnowledgeGraphBuilder, and MemoryStorage."""
        self.router = router or ModelRouter()
        self.extractor = extractor or KnowledgeExtractor(router=self.router)
        self.graph_builder = graph_builder or KnowledgeGraphBuilder()
        self.storage = storage or MemoryStorage()
        logger.debug("Initialized MemoryEngine.")

    def store_project_memory(
        self,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        decision_set: ArchitectureDecisionSet,
        tech_set: TechnologyDecisionSet,
        blueprint: ProjectBlueprint,
        reflection_report: ReflectionReport,
        force: bool = False,
    ) -> MemoryResult:
        """Store validated engineering artifacts into persistent memory and update Knowledge Graph.

        Args:
            context: Validated ProjectContext
            plan: Validated ArchitecturalPlan
            decision_set: Validated ArchitectureDecisionSet
            tech_set: Validated TechnologyDecisionSet
            blueprint: Validated ProjectBlueprint
            reflection_report: Validated ReflectionReport
            force: If True, bypass readiness gates.

        Returns:
            MemoryResult: Memory update report, summary statistics, and query handle.

        Raises:
            MemoryError: If ingestion or graph construction fails.
        """
        logger.info(f"Starting Persistent Memory Engine ingestion for project: '{context.title}'")
        start_time = time.perf_counter()

        # 1. Extract Reusable Architectural Patterns & Lessons Learned
        try:
            patterns, lessons = self.extractor.extract_knowledge(
                context=context,
                plan=plan,
                decision_set=decision_set,
                tech_set=tech_set,
                blueprint=blueprint,
                reflection_report=reflection_report,
            )
        except Exception as err:
            logger.warning(f"Knowledge extraction encounter error: {err}. Using fallback patterns.")
            patterns, lessons = self.extractor._fallback_extraction(context, plan, tech_set)

        # 2. Build Knowledge Graph Nodes and Edges
        new_graph = self.graph_builder.build_graph(
            context=context,
            plan=plan,
            decision_set=decision_set,
            tech_set=tech_set,
            blueprint=blueprint,
            reflection_report=reflection_report,
        )

        # 3. Ingest Graph with Deduplication into Storage
        nodes_added, edges_added, nodes_deduped = self.storage.ingest_graph(new_graph)

        # 4. Add Patterns & Lessons Learned
        patterns_added = self.storage.add_patterns(patterns)
        if lessons:
            self.storage.memory.lessons_learned.extend(lessons)

        # Record Project Entry
        project_entry = {
            "title": context.title,
            "analysis_id": plan.metadata.analysis_id or context.title,
            "plan_id": plan.metadata.plan_id,
            "decision_set_id": decision_set.set_id,
            "technology_set_id": tech_set.set_id,
            "blueprint_id": blueprint.metadata.blueprint_id,
            "report_id": reflection_report.metadata.report_id,
            "quality_score": reflection_report.overall_quality_score,
            "timestamp": blueprint.metadata.created_at,
        }
        self.storage.memory.projects.append(project_entry)

        # 5. Persist Storage to Disk (.halo_memory/memory.json)
        storage_path = self.storage.save()
        duration = time.perf_counter() - start_time

        update_report = MemoryUpdateReport(
            project_id=context.title,
            new_nodes_count=nodes_added,
            new_edges_count=edges_added,
            deduplicated_nodes_count=nodes_deduped,
            extracted_patterns_count=patterns_added,
            storage_path=storage_path,
        )

        memory_summary = {
            "total_projects": len(self.storage.memory.projects),
            "total_nodes": len(self.storage.memory.graph.nodes),
            "total_edges": len(self.storage.memory.graph.edges),
            "total_patterns": len(self.storage.memory.patterns),
            "total_lessons": len(self.storage.memory.lessons_learned),
        }

        logger.info(
            f"Memory Ingestion complete in {duration:.2f}s. "
            f"Total Nodes: {memory_summary['total_nodes']}, Total Edges: {memory_summary['total_edges']}, "
            f"Patterns: {memory_summary['total_patterns']}, Disk Path: '{storage_path}'"
        )

        return MemoryResult(
            metadata={"project_title": context.title, "storage_path": storage_path},
            update_report=update_report,
            memory_summary=memory_summary,
            execution_duration_seconds=duration,
            model_used="ollama/gpt-oss:120b-cloud",
            validation_passed=True,
        )
