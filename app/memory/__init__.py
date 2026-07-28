"""Persistent Memory & Knowledge Graph Package for Halo AI."""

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
from app.memory.exceptions import (
    MemoryError,
    KnowledgeExtractionError,
    GraphConstructionError,
    DuplicateKnowledgeError,
)
from app.memory.storage import MemoryStorage
from app.memory.graph_builder import KnowledgeGraphBuilder
from app.memory.extractor import KnowledgeExtractor
from app.memory.engine import MemoryEngine

__all__ = [
    "EntityType",
    "RelationType",
    "GraphNode",
    "GraphEdge",
    "KnowledgeGraph",
    "EngineeringPattern",
    "EngineeringMemory",
    "MemoryUpdateReport",
    "MemoryResult",
    "MemoryError",
    "KnowledgeExtractionError",
    "GraphConstructionError",
    "DuplicateKnowledgeError",
    "MemoryStorage",
    "KnowledgeGraphBuilder",
    "KnowledgeExtractor",
    "MemoryEngine",
]
