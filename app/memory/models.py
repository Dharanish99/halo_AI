"""Data models for Persistent Memory and Knowledge Graph."""

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class EntityType(str, Enum):
    """Entities represented as nodes in the Knowledge Graph."""

    PROJECT = "PROJECT"
    REQUIREMENT = "REQUIREMENT"
    SUBSYSTEM = "SUBSYSTEM"
    ARCHITECTURE_DECISION = "ARCHITECTURE_DECISION"
    TECHNOLOGY_DECISION = "TECHNOLOGY_DECISION"
    TECHNOLOGY = "TECHNOLOGY"
    PATTERN = "PATTERN"
    RISK = "RISK"
    MITIGATION = "MITIGATION"
    REFLECTION_FINDING = "REFLECTION_FINDING"
    BLUEPRINT_SECTION = "BLUEPRINT_SECTION"


class RelationType(str, Enum):
    """Inter-entity relationship types in the Knowledge Graph."""

    SATISFIES = "SATISFIES"
    DEPENDS_ON = "DEPENDS_ON"
    USES = "USES"
    IMPLEMENTS = "IMPLEMENTS"
    MITIGATES = "MITIGATES"
    DERIVED_FROM = "DERIVED_FROM"
    AFFECTS = "AFFECTS"
    REFERENCES = "REFERENCES"
    SUPERSEDES = "SUPERSEDES"
    RELATED_TO = "RELATED_TO"


class GraphNode(BaseModel):
    """Typed node in the Knowledge Graph."""

    node_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this node.")
    entity_type: EntityType = Field(..., description="Entity category enum.")
    label: str = Field(..., description="Human-readable node label or name.")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Custom properties.")
    provenance: Dict[str, Any] = Field(default_factory=dict, description="Provenance tracking metadata (project, IDs, timestamp).")


class GraphEdge(BaseModel):
    """Typed directed edge between two nodes in the Knowledge Graph."""

    edge_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique UUID for this edge.")
    source_id: str = Field(..., description="Source node_id.")
    target_id: str = Field(..., description="Target node_id.")
    relation_type: RelationType = Field(..., description="Relationship classification enum.")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Edge metadata or integration notes.")


class KnowledgeGraph(BaseModel):
    """Complete graph structure containing nodes and directed edges."""

    nodes: List[GraphNode] = Field(default_factory=list, description="All graph nodes.")
    edges: List[GraphEdge] = Field(default_factory=list, description="All directed graph edges.")


class EngineeringPattern(BaseModel):
    """Reusable architectural pattern extracted from validated engineering artifacts."""

    pattern_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique pattern identifier.")
    title: str = Field(..., description="Pattern title e.g. 'Async Worker Queue Partitioning'.")
    category: str = Field(default="Architecture", description="Pattern domain e.g. Architecture, Tech Stack, Security.")
    problem_statement: str = Field(..., description="Problem context addressed by pattern.")
    solution_approach: str = Field(..., description="Solution architecture details.")
    reusable_subsystems: List[str] = Field(default_factory=list, description="Associated subsystems.")
    recommended_tech_stack: List[str] = Field(default_factory=list, description="Associated technology stack.")
    provenance: Dict[str, Any] = Field(default_factory=dict, description="Source provenance metadata.")


class EngineeringMemory(BaseModel):
    """Global persistent engineering memory store across projects."""

    projects: List[Dict[str, Any]] = Field(default_factory=list)
    requirements: List[Dict[str, Any]] = Field(default_factory=list)
    patterns: List[EngineeringPattern] = Field(default_factory=list)
    architecture_decisions: List[Dict[str, Any]] = Field(default_factory=list)
    technology_decisions: List[Dict[str, Any]] = Field(default_factory=list)
    risks: List[Dict[str, Any]] = Field(default_factory=list)
    mitigations: List[Dict[str, Any]] = Field(default_factory=list)
    quality_attributes: List[Dict[str, Any]] = Field(default_factory=list)
    lessons_learned: List[Dict[str, Any]] = Field(default_factory=list)
    reflection_findings: List[Dict[str, Any]] = Field(default_factory=list)
    graph: KnowledgeGraph = Field(default_factory=KnowledgeGraph)


class MemoryUpdateReport(BaseModel):
    """Summary report of a memory ingestion run."""

    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique report UUID.")
    project_id: str = Field(default="", description="Originating project title or ID.")
    new_nodes_count: int = Field(default=0, description="New nodes inserted into graph.")
    new_edges_count: int = Field(default=0, description="New edges inserted into graph.")
    deduplicated_nodes_count: int = Field(default=0, description="Duplicate nodes detected and merged.")
    extracted_patterns_count: int = Field(default=0, description="New architectural patterns extracted.")
    storage_path: str = Field(default="", description="Absolute path to persistent storage file.")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC timestamp.",
    )


class MemoryResult(BaseModel):
    """Execution output returned by MemoryEngine."""

    metadata: Dict[str, Any] = Field(default_factory=dict)
    update_report: MemoryUpdateReport = Field(...)
    memory_summary: Dict[str, Any] = Field(default_factory=dict)
    execution_duration_seconds: float = Field(default=0.0)
    model_used: str = Field(default="ollama/gpt-oss:120b-cloud")
    validation_passed: bool = Field(default=True)
