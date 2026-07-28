"""Unit test suite for Persistent Memory & Knowledge Graph Engine."""

import pytest
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

from app.intelligence import LLMResponse, TokenUsage
from app.understanding.models import ProjectContext, Requirement
from app.planning.models import ArchitecturalPlan, PlanMetadata, Subsystem, ArchitectureStyle, ArchitecturalRisk
from app.decisions.models import ArchitectureDecisionSet, ArchitectureDecisionRecord, DecisionCategory
from app.technology.models import TechnologyDecisionSet, TechnologyDecisionRecord, TechCategory, TechnologyRecommendation, TechnologyProfile, CompatibilityEdge
from app.blueprint.models import ProjectBlueprint, BlueprintMetadata, BlueprintSection, SectionType
from app.reflection.models import ReflectionReport, ReflectionMetadata, ReflectionFinding, ReflectionCategory, FindingSeverity
from app.memory.models import (
    EntityType,
    RelationType,
    GraphNode,
    GraphEdge,
    KnowledgeGraph,
    EngineeringPattern,
    EngineeringMemory,
    MemoryUpdateReport,
    MemoryResult,
)
from app.memory.graph_builder import KnowledgeGraphBuilder
from app.memory.storage import MemoryStorage
from app.memory.extractor import KnowledgeExtractor
from app.memory.engine import MemoryEngine


# --- Enum and Model Tests ---

def test_memory_enums():
    """Test EntityType and RelationType enums."""
    assert EntityType.PROJECT.value == "PROJECT"
    assert EntityType.REQUIREMENT.value == "REQUIREMENT"
    assert EntityType.ARCHITECTURE_DECISION.value == "ARCHITECTURE_DECISION"
    assert EntityType.TECHNOLOGY.value == "TECHNOLOGY"
    assert RelationType.SATISFIES.value == "SATISFIES"
    assert RelationType.DERIVED_FROM.value == "DERIVED_FROM"
    assert RelationType.USES.value == "USES"


def test_engineering_memory_model_creation():
    """Test EngineeringMemory and GraphNode model creation."""
    node = GraphNode(
        entity_type=EntityType.PROJECT,
        label="Interview Assistant SaaS",
        properties={"domain": "AI"},
        provenance={"analysis_id": "a1"},
    )
    edge = GraphEdge(
        source_id=node.node_id,
        target_id="req-1",
        relation_type=RelationType.SATISFIES,
    )
    graph = KnowledgeGraph(nodes=[node], edges=[edge])
    pattern = EngineeringPattern(
        title="Async Worker Transcode Queue",
        category="Architecture",
        problem_statement="Video processing latency",
        solution_approach="Decouple web app from worker pool via Redis queue",
        reusable_subsystems=["VideoTranscoder"],
        recommended_tech_stack=["FastAPI", "Redis", "Celery"],
    )

    mem = EngineeringMemory(patterns=[pattern], graph=graph)
    assert len(mem.patterns) == 1
    assert mem.patterns[0].title == "Async Worker Transcode Queue"
    assert len(mem.graph.nodes) == 1
    assert mem.graph.nodes[0].entity_type == EntityType.PROJECT


# --- KnowledgeGraphBuilder Tests ---

def test_knowledge_graph_builder_synthesizes_nodes_and_edges():
    """Test KnowledgeGraphBuilder creating nodes and directed edges across all 6 artifacts."""
    builder = KnowledgeGraphBuilder()

    context = ProjectContext(
        title="AI Interview Assistant",
        summary="Candidate video response evaluation platform",
        functional_requirements=[Requirement(title="Candidate Video Recording", description="Record responses")],
    )
    plan = ArchitecturalPlan(
        architecture_style=ArchitectureStyle.MODULAR_MONOLITH,
        major_subsystems=[Subsystem(name="VideoProcessing", responsibility="Transcode candidate videos")],
        architectural_risks=[ArchitecturalRisk(risk="High upload latency", rationale="Large payload size", mitigation="Use direct S3 presigned URLs")],
        metadata=PlanMetadata(analysis_id="a-1", plan_id="p-1"),
    )
    dec_set = ArchitectureDecisionSet(
        set_id="d-1",
        decisions=[
            ArchitectureDecisionRecord(
                title="Adopt Modular Monolith",
                category=DecisionCategory.STRUCTURE,
                decision_intent="Maintainability",
                context="System architecture context",
                decision="Modular Monolith",
                rationale="Isolates subsystem domains",
                selected_alternative="Modular Monolith",
                related_subsystems=["VideoProcessing"],
            )
        ],
    )
    tech_set = TechnologyDecisionSet(
        set_id="t-1",
        recommendations=[
            TechnologyDecisionRecord(
                tdr_number=1,
                category=TechCategory.BACKEND,
                recommendation=TechnologyRecommendation(
                    profile=TechnologyProfile(name="FastAPI"),
                    recommended_name="FastAPI",
                    version_strategy="Latest Stable",
                    rationale="High throughput async backend",
                ),
            )
        ],
        compatibility_matrix=[CompatibilityEdge(source_tech="FastAPI", target_tech="PostgreSQL", compatibility_status="COMPATIBLE")],
    )
    blueprint = ProjectBlueprint(
        metadata=BlueprintMetadata(blueprint_id="bp-1"),
        sections=[BlueprintSection(section_type=SectionType.EXECUTIVE_SUMMARY, title="Exec Summary", content="Overview")],
    )
    reflection_report = ReflectionReport(
        metadata=ReflectionMetadata(report_id="rep-1"),
        findings=[
            ReflectionFinding(
                category=ReflectionCategory.SECURITY,
                severity=FindingSeverity.HIGH,
                title="Unencrypted S3 Bucket",
                description="S3 bucket missing SSE-KMS",
                recommendation="Enable SSE-KMS",
            )
        ],
    )

    graph = builder.build_graph(context, plan, dec_set, tech_set, blueprint, reflection_report)

    assert isinstance(graph, KnowledgeGraph)
    assert len(graph.nodes) >= 6
    assert len(graph.edges) >= 3

    node_types = {n.entity_type for n in graph.nodes}
    assert EntityType.PROJECT in node_types
    assert EntityType.REQUIREMENT in node_types
    assert EntityType.SUBSYSTEM in node_types
    assert EntityType.ARCHITECTURE_DECISION in node_types
    assert EntityType.TECHNOLOGY in node_types
    assert EntityType.REFLECTION_FINDING in node_types


# --- MemoryStorage Tests ---

def test_memory_storage_persistence_deduplication_and_query_apis(tmp_path):
    """Test MemoryStorage saving to disk, node deduplication, and Query APIs."""
    storage = MemoryStorage(storage_dir=tmp_path)

    node1 = GraphNode(node_id="n1", entity_type=EntityType.TECHNOLOGY, label="FastAPI", properties={"category": "BACKEND"}, provenance={"title": "Interview Assistant SaaS"})
    node2 = GraphNode(node_id="n2", entity_type=EntityType.TECHNOLOGY, label="FastAPI", properties={"category": "BACKEND"}, provenance={"title": "Interview Assistant SaaS"})
    node3 = GraphNode(node_id="n3", entity_type=EntityType.ARCHITECTURE_DECISION, label="ADR-001: Modular Monolith Architecture", properties={"subsystem": "VideoProcessing"}, provenance={"title": "Interview Assistant SaaS"})

    edge = GraphEdge(source_id="n1", target_id="n3", relation_type=RelationType.DERIVED_FROM)
    graph = KnowledgeGraph(nodes=[node1, node2, node3], edges=[edge])

    nodes_added, edges_added, deduped = storage.ingest_graph(graph)

    assert nodes_added == 2  # FastAPI node1 & ADR node3 added, node2 deduped
    assert deduped == 1

    pattern = EngineeringPattern(
        title="Async Transcoding Pipeline",
        category="Architecture",
        problem_statement="High video processing overhead",
        solution_approach="Decouple transcoder",
    )
    storage.add_patterns([pattern])
    storage_path = storage.save()

    assert Path(storage_path).exists()

    # Query API 1: find_related_decisions
    decisions = storage.find_related_decisions("architecture")
    assert len(decisions) == 1

    # Query API 2: find_technology_combinations
    techs = storage.find_technology_combinations("BACKEND")
    assert len(techs) == 1
    assert techs[0]["name"] == "FastAPI"

    # Query API 3: find_reusable_patterns
    patterns_found = storage.find_reusable_patterns("Transcoding")
    assert len(patterns_found) == 1
    assert patterns_found[0].title == "Async Transcoding Pipeline"

    # Query API 4: find_projects_using_technology
    projs = storage.find_projects_using_technology("FastAPI")
    assert len(projs) == 1
    assert projs[0] == "Interview Assistant SaaS"


# --- MemoryEngine Tests ---

@patch("app.intelligence.router.ModelRouter.generate")
def test_memory_engine_successful_execution(mock_router_generate, tmp_path):
    """Test MemoryEngine executing full memory ingestion and persisting knowledge graph."""
    sample_extracted_json = {
        "patterns": [
            {
                "title": "Decoupled Video Processing Pipeline",
                "category": "Architecture",
                "problem_statement": "Prevent synchronous web thread blockage during media transcode.",
                "solution_approach": "Publish upload events to Redis stream and process via worker pool.",
                "reusable_subsystems": ["VideoProcessing"],
                "recommended_tech_stack": ["FastAPI", "Redis", "Celery"]
            }
        ],
        "lessons_learned": [
            {
                "topic": "S3 Encryption",
                "observation": "Raw S3 buckets require SSE-KMS",
                "recommendation": "Enforce KMS encryption default policies"
            }
        ]
    }

    mock_response = LLMResponse(
        content=json.dumps(sample_extracted_json),
        model="ollama/gpt-oss:120b-cloud",
        provider="ollama_cloud",
        tokens=TokenUsage(total_tokens=300),
        latency=2.1,
    )
    mock_router_generate.return_value = mock_response

    storage = MemoryStorage(storage_dir=tmp_path)
    engine = MemoryEngine(storage=storage)

    context = ProjectContext(
        title="Interview Assistant SaaS",
        functional_requirements=[Requirement(title="Recording", description="Record responses")],
    )
    plan = ArchitecturalPlan(
        major_subsystems=[Subsystem(name="CoreWeb", responsibility="Web serving")],
        metadata=PlanMetadata(analysis_id="a-1", plan_id="p-1"),
    )
    dec_set = ArchitectureDecisionSet(set_id="d-1")
    tech_set = TechnologyDecisionSet(
        set_id="t-1",
        recommendations=[
            TechnologyDecisionRecord(
                tdr_number=1,
                category=TechCategory.BACKEND,
                recommendation=TechnologyRecommendation(
                    profile=TechnologyProfile(name="FastAPI"),
                    recommended_name="FastAPI",
                    version_strategy="Latest Stable",
                    rationale="Async backend",
                ),
            )
        ],
    )
    blueprint = ProjectBlueprint(metadata=BlueprintMetadata(blueprint_id="bp-1"))
    reflection_report = ReflectionReport(metadata=ReflectionMetadata(report_id="rep-1"))

    result = engine.store_project_memory(
        context=context,
        plan=plan,
        decision_set=dec_set,
        tech_set=tech_set,
        blueprint=blueprint,
        reflection_report=reflection_report,
    )

    assert isinstance(result, MemoryResult)
    assert result.update_report.new_nodes_count >= 2
    assert result.memory_summary["total_patterns"] >= 1
    assert Path(result.update_report.storage_path).exists()
