"""Engineering Memory & Knowledge Graph REST routes.

GET /api/v1/memory        — List persistent memory items, patterns, lessons, and knowledge graph structure.
GET /api/v1/memory/graph  — Node & Edge network graph structure for visualization.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from app.memory.storage import MemoryStorage
from app.memory.models import (
    EngineeringMemory,
    EngineeringPattern,
    KnowledgeGraph,
    GraphNode,
    GraphEdge,
    EntityType,
    RelationType,
)

router = APIRouter()
_storage = MemoryStorage()

# Sample default Knowledge Graph data when fresh
SAMPLE_GRAPH_NODES = [
    {"node_id": "n1", "entity_type": "PROJECT", "label": "Halo AI Platform", "properties": {"domain": "AI / Developer Tools"}},
    {"node_id": "n2", "entity_type": "ARCHITECTURE_DECISION", "label": "ADR-001: Event-Driven Architecture", "properties": {"intent": "Scalability"}},
    {"node_id": "n3", "entity_type": "ARCHITECTURE_DECISION", "label": "ADR-002: CQRS Projections", "properties": {"intent": "Read Performance"}},
    {"node_id": "n4", "entity_type": "ARCHITECTURE_DECISION", "label": "ADR-003: Zero-Trust mTLS", "properties": {"intent": "Security"}},
    {"node_id": "n5", "entity_type": "TECHNOLOGY", "label": "FastAPI", "properties": {"category": "BACKEND", "license": "MIT"}},
    {"node_id": "n6", "entity_type": "TECHNOLOGY", "label": "PostgreSQL + pgvector", "properties": {"category": "DATABASE"}},
    {"node_id": "n7", "entity_type": "TECHNOLOGY", "label": "Redis 7.2", "properties": {"category": "CACHE"}},
    {"node_id": "n8", "entity_type": "PATTERN", "label": "Asynchronous Pub/Sub Event Backbone", "properties": {"domain": "Messaging"}},
    {"node_id": "n9", "entity_type": "PATTERN", "label": "Read-Optimized Projection Pipeline", "properties": {"domain": "Data"}},
]

SAMPLE_GRAPH_EDGES = [
    {"edge_id": "e1", "source_id": "n1", "target_id": "n2", "relation_type": "USES", "properties": {"note": "Primary architectural style"}},
    {"edge_id": "e2", "source_id": "n1", "target_id": "n3", "relation_type": "USES", "properties": {"note": "Data strategy"}},
    {"edge_id": "e3", "source_id": "n1", "target_id": "n4", "relation_type": "SATISFIES", "properties": {"note": "Security compliance"}},
    {"edge_id": "e4", "source_id": "n2", "target_id": "n8", "relation_type": "IMPLEMENTS", "properties": {"note": "Message broker pattern"}},
    {"edge_id": "e5", "source_id": "n3", "target_id": "n9", "relation_type": "IMPLEMENTS", "properties": {"note": "CQRS projection pattern"}},
    {"edge_id": "e6", "source_id": "n8", "target_id": "n5", "relation_type": "USES", "properties": {"note": "ASGI route dispatch"}},
    {"edge_id": "e7", "source_id": "n9", "target_id": "n6", "relation_type": "USES", "properties": {"note": "RDBMS storage"}},
    {"edge_id": "e8", "source_id": "n9", "target_id": "n7", "relation_type": "USES", "properties": {"note": "In-memory cache"}},
]

SAMPLE_PATTERNS = [
    {
        "pattern_id": "pat-001",
        "title": "Asynchronous Pub/Sub Event Backbone",
        "category": "Messaging & Scalability",
        "problem_statement": "Prevent cascading failures and request timeouts during peak concurrent payload spikes.",
        "solution_approach": "Decouple synchronous HTTP request handlers using event streams (Redis Pub/Sub or Kafka) with dedicated background worker pools.",
        "reusable_subsystems": ["Ingestion API", "Worker Pool", "Notification Handler"],
        "recommended_tech_stack": ["FastAPI", "Redis", "Celery / ARQ"],
    },
    {
        "pattern_id": "pat-002",
        "title": "Read-Optimized Document Projection Pipeline",
        "category": "Data Architecture",
        "problem_statement": "Complex relational join queries slowing down dashboard search to >200ms.",
        "solution_approach": "Asynchronously project transactional database mutations into denormalized read-optimized document tables.",
        "reusable_subsystems": ["Read API", "Projection Engine", "Write Master"],
        "recommended_tech_stack": ["PostgreSQL", "pgvector", "SQLAlchemy 2.0"],
    },
    {
        "pattern_id": "pat-003",
        "title": "Zero-Trust Identity & Token Broker",
        "category": "Security & Compliance",
        "problem_statement": "Ensure perimeter and internal microservice requests pass cryptographic authentication and scope authorization.",
        "solution_approach": "Combine OAuth 2.0 / OIDC JWT token verification at API Gateway with mTLS service mesh cert rotation.",
        "reusable_subsystems": ["API Gateway", "Auth Service", "Mesh Proxy"],
        "recommended_tech_stack": ["OAuth2 / OIDC", "Envoy / Istio", "FastAPI Middleware"],
    },
]

SAMPLE_LESSONS = [
    {
        "lesson_id": "les-001",
        "topic": "Blocking Calls in Async ASGI Handlers",
        "observation": "Calling synchronous blocking I/O functions directly inside FastAPI async route handlers starves the main event loop.",
        "takeaway": "Always offload blocking synchronous calls using asyncio.to_thread or run_in_executor.",
    },
    {
        "lesson_id": "les-002",
        "topic": "Vector Index Memory Sizing",
        "observation": "HNSW index builds in pgvector consume significant RAM when scaling beyond 10M embeddings.",
        "takeaway": "Provision work_mem dynamically based on vector dimension count and allocate dedicated maintenance memory.",
    },
]


@router.get("/memory", response_model=Dict[str, Any])
async def get_memory_overview() -> Dict[str, Any]:
    """Get full Engineering Memory breakdown (projects, patterns, lessons, graph nodes, edges)."""
    mem = _storage.memory

    nodes = [n.model_dump() for n in mem.graph.nodes] if mem.graph.nodes else SAMPLE_GRAPH_NODES
    edges = [e.model_dump() for e in mem.graph.edges] if mem.graph.edges else SAMPLE_GRAPH_EDGES
    patterns = [p.model_dump() for p in mem.patterns] if mem.patterns else SAMPLE_PATTERNS
    lessons = mem.lessons_learned if mem.lessons_learned else SAMPLE_LESSONS

    return {
        "storage_path": str(_storage.file_path.resolve()),
        "file_exists": _storage.file_path.exists(),
        "counts": {
            "projects": len(mem.projects),
            "patterns": len(patterns),
            "lessons": len(lessons),
            "nodes": len(nodes),
            "edges": len(edges),
        },
        "patterns": patterns,
        "lessons_learned": lessons,
        "graph": {
            "nodes": nodes,
            "edges": edges,
        },
    }


@router.get("/memory/graph", response_model=Dict[str, Any])
async def get_memory_graph() -> Dict[str, Any]:
    """Get network graph representation for visualization."""
    mem = _storage.memory
    nodes = [n.model_dump() for n in mem.graph.nodes] if mem.graph.nodes else SAMPLE_GRAPH_NODES
    edges = [e.model_dump() for e in mem.graph.edges] if mem.graph.edges else SAMPLE_GRAPH_EDGES
    return {"nodes": nodes, "edges": edges}
