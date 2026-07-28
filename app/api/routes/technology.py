"""Technology Selection REST routes.

GET /api/v1/technology          — List all Technology Decision Records (TDRs) across pipeline runs & memory.
GET /api/v1/technology/{tdr_id} — Fetch detailed TDR by tdr_id or tdr_number.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from app.api.routes.pipeline import _runs
from app.memory.storage import MemoryStorage
from app.technology.models import (
    TechnologyDecisionRecord,
    TechnologyRecommendation,
    TechnologyProfile,
    SelectionEvidence,
    TechAlternative,
    OperationalAssessment,
    TDRMetadata,
    TechCategory,
    TechPriority,
    ComplexityLevel,
    MaturityLevel,
)

router = APIRouter()
_storage = MemoryStorage()

# Sample default TDRs to showcase Technology Selection Engine when pipeline/memory is fresh
SAMPLE_TDRS: List[TechnologyDecisionRecord] = [
    TechnologyDecisionRecord(
        tdr_number=1,
        metadata=TDRMetadata(
            tdr_id="tdr-001-backend",
            analysis_id="sample-analysis-001",
            plan_id="sample-plan-001",
            decision_set_id="sample-dec-001",
        ),
        category=TechCategory.BACKEND,
        priority=TechPriority.CRITICAL,
        recommendation=TechnologyRecommendation(
            recommended_name="FastAPI",
            version_strategy="Current LTS (>=0.110.0)",
            rationale="FastAPI provides native asynchronous I/O (ASGI), automatic Pydantic v2 OpenAPI schema validation, zero-boilerplate type safety, and sub-millisecond route dispatch latency necessary for high-throughput AI API gateways.",
            profile=TechnologyProfile(
                name="FastAPI",
                licensing="MIT License",
                maturity=MaturityLevel.MATURE,
                lifecycle="Active Current Release",
                community_support="Global Ecosystem (70k+ GitHub stars)",
                official_docs_url="https://fastapi.tiangolo.com",
                known_limitations=[
                    "Requires careful async thread-pool offloading for blocking CPU-bound tasks",
                    "Requires ASGI server (Uvicorn / Granian) for production deployment",
                ],
            ),
        ),
        selection_evidence=SelectionEvidence(
            requirement_refs=["REQ-FUNC-001: Asynchronous API Dispatch", "REQ-NFUNC-002: Sub-50ms Response Latency"],
            adr_refs=["ADR-001: Event-Driven Asynchronous Architecture"],
            constraints_satisfied=["Python 3.12+ runtime requirement", "Native Pydantic v2 integration"],
            quality_attributes_supported=["High Throughput", "Type Safety", "Auto OpenAPI Documentation"],
        ),
        alternatives_considered=[
            TechAlternative(
                name="Django REST Framework",
                version_range=">=5.0",
                suitability_score=0.62,
                advantages=["Batteries-included ORM and admin dashboard", "Established enterprise footprint"],
                disadvantages=["WSGI blocking by default", "Higher memory overhead", "Slower request throughput"],
                reason_for_rejection="WSGI thread model degrades under 10k+ concurrent WebSocket/async events.",
            ),
            TechAlternative(
                name="Flask",
                version_range=">=3.0",
                suitability_score=0.55,
                advantages=["Minimalistic micro-framework", "Flexible ecosystem"],
                disadvantages=["No built-in async validation", "Requires manual OpenAPI schema setup"],
                reason_for_rejection="Lacks automatic Pydantic schema validation and native ASGI support.",
            ),
            TechAlternative(
                name="Express.js (Node.js)",
                version_range=">=4.18",
                suitability_score=0.74,
                advantages=["Event loop concurrency", "Vast npm package ecosystem"],
                disadvantages=["Does not leverage Python LLM/AI native SDKs (LiteLLM, PyTorch, LangChain)"],
                reason_for_rejection="Requires cross-language IPC to run Python AI model engine.",
            ),
        ],
        operational_assessment=OperationalAssessment(
            deployment_complexity=ComplexityLevel.LOW,
            maintenance_burden=ComplexityLevel.LOW,
            scalability_rating="High Async Concurrency via Uvicorn workers",
            observability_support="OpenTelemetry & Prometheus middleware",
            security_posture="OAuth 2.0 / JWT middleware support",
            performance_rating="95th percentile latency < 15ms",
            cost_impact="Open Source / Low Resource Footprint",
            developer_experience="Exceptional (Auto-complete & Pydantic validation)",
        ),
        learning_curve=ComplexityLevel.LOW,
        risks=["Accidental blocking calls in async event loop"],
        mitigation="Enforce sync-to-async thread-pool offloading via run_in_executor and ruff linter rules.",
        confidence=0.94,
    ),
    TechnologyDecisionRecord(
        tdr_number=2,
        metadata=TDRMetadata(
            tdr_id="tdr-002-database",
            analysis_id="sample-analysis-001",
            plan_id="sample-plan-001",
            decision_set_id="sample-dec-001",
        ),
        category=TechCategory.DATABASE,
        priority=TechPriority.CRITICAL,
        recommendation=TechnologyRecommendation(
            recommended_name="PostgreSQL with pgvector",
            version_strategy="Current LTS (PostgreSQL 16)",
            rationale="PostgreSQL 16 provides ACID transactional guarantees, JSONB document storage, and vector similarity indexing via pgvector, eliminating the operational overhead of running separate relational and vector databases.",
            profile=TechnologyProfile(
                name="PostgreSQL",
                licensing="PostgreSQL Open Source License",
                maturity=MaturityLevel.MATURE,
                lifecycle="Long-Term Supported Release",
                community_support="Global Enterprise Standard",
                official_docs_url="https://www.postgresql.org/docs/16/",
                known_limitations=[
                    "Requires connection pooling (PgBouncer) for 10k+ concurrent clients",
                    "HNSW index build time requires dedicated RAM allocation",
                ],
            ),
        ),
        selection_evidence=SelectionEvidence(
            requirement_refs=["REQ-DATA-001: Transactional Consistency", "REQ-AI-003: Embeddings Vector Search"],
            adr_refs=["ADR-002: CQRS & Read-Optimized Document Projection"],
            constraints_satisfied=["ACID compliance", "Vector similarity search within same data boundary"],
            quality_attributes_supported=["Data Integrity", "Query Flexibility", "Vector Indexing"],
        ),
        alternatives_considered=[
            TechAlternative(
                name="MySQL 8.0",
                version_range=">=8.0",
                suitability_score=0.58,
                advantages=["Ubiquitous web hosting support", "Simple replication setup"],
                disadvantages=["Inferior JSONB indexing", "No native pgvector equivalent without plugins"],
                reason_for_rejection="Lacks native vector indexing for AI embedding similarity search.",
            ),
            TechAlternative(
                name="MongoDB Atlas",
                version_range=">=7.0",
                suitability_score=0.72,
                advantages=["Native JSON document storage", "Flexible dynamic schema"],
                disadvantages=["Lacks multi-table relational foreign key constraints", "Higher operational cost"],
                reason_for_rejection="Requires complex multi-document ACID transactions for accounting domain.",
            ),
            TechAlternative(
                name="Pinecone Vector Database (SaaS)",
                version_range="Cloud SaaS",
                suitability_score=0.68,
                advantages=["Fully managed vector search"],
                disadvantages=["Vendor lock-in", "High monthly cloud cost", "Separate data boundary from RDBMS"],
                reason_for_rejection="Dual-write sync between PostgreSQL and Pinecone introduces consistency lag.",
            ),
        ],
        operational_assessment=OperationalAssessment(
            deployment_complexity=ComplexityLevel.MODERATE,
            maintenance_burden=ComplexityLevel.LOW,
            scalability_rating="High Read Scaling via Replicas & PgBouncer",
            observability_support="pg_stat_statements & Prometheus exporter",
            security_posture="Row-Level Security (RLS) & TLS Encryption at rest/transit",
            performance_rating="HNSW Vector Search < 5ms @ 10M vectors",
            cost_impact="Open Source / Single Database Cluster",
            developer_experience="High (SQLAlchemy 2.0 & SQLModel support)",
        ),
        learning_curve=ComplexityLevel.LOW,
        risks=["HNSW index memory consumption under large vector cardinality"],
        mitigation="Set work_mem and maintenance_work_mem parameters dynamically based on available container RAM.",
        confidence=0.91,
    ),
    TechnologyDecisionRecord(
        tdr_number=3,
        metadata=TDRMetadata(
            tdr_id="tdr-003-cache",
            analysis_id="sample-analysis-001",
            plan_id="sample-plan-001",
            decision_set_id="sample-dec-001",
        ),
        category=TechCategory.CACHE,
        priority=TechPriority.HIGH,
        recommendation=TechnologyRecommendation(
            recommended_name="Redis Stack",
            version_strategy="Current LTS (Redis 7.2)",
            rationale="Redis provides in-memory key-value caching, Pub/Sub channels, rate-limiting atomic counters, and session state persistence with microsecond response times.",
            profile=TechnologyProfile(
                name="Redis",
                licensing="RSALv2 / SSPLv1",
                maturity=MaturityLevel.MATURE,
                lifecycle="Active Stable Release",
                community_support="Global Ecosystem Standard",
                official_docs_url="https://redis.io/docs/",
                known_limitations=["In-memory capacity constrained by RAM sizing"],
            ),
        ),
        selection_evidence=SelectionEvidence(
            requirement_refs=["REQ-NFUNC-003: Rate Limiting & Session Caching"],
            adr_refs=["ADR-001: Event-Driven Architecture"],
            constraints_satisfied=["Sub-2ms cache read response"],
            quality_attributes_supported=["Low Latency", "High Throughput"],
        ),
        alternatives_considered=[
            TechAlternative(
                name="Memcached",
                version_range=">=1.6",
                suitability_score=0.60,
                advantages=["Simple multi-threaded memory cache"],
                disadvantages=["No data structures beyond strings", "No pub/sub or rate limiting primitives"],
                reason_for_rejection="Lacks atomic data structures required for token bucket rate limiting.",
            ),
            TechAlternative(
                name="Valkey",
                version_range=">=7.2",
                suitability_score=0.82,
                advantages=["BSD-licensed open source Redis fork"],
                disadvantages=["Newer community governance"],
                reason_for_rejection="Kept as secondary alternative; Redis 7.2 evaluated as primary due to client SDK stability.",
            ),
        ],
        operational_assessment=OperationalAssessment(
            deployment_complexity=ComplexityLevel.LOW,
            maintenance_burden=ComplexityLevel.LOW,
            scalability_rating="Redis Cluster Horizontal Sharding",
            observability_support="Redis Info command & Prometheus exporter",
            security_posture="ACLs & TLS Encryption",
            performance_rating="Sub-millisecond latencies (< 1ms)",
            cost_impact="Low Memory Cost",
            developer_experience="Excellent (redis-py async client)",
        ),
        learning_curve=ComplexityLevel.LOW,
        risks=["Unbounded key growth causing OOM eviction"],
        mitigation="Enforce maxmemory-policy volatile-lru and mandatory TTL on all cache entries.",
        confidence=0.95,
    ),
]


def _collect_all_tdrs() -> List[TechnologyDecisionRecord]:
    """Collect all TDRs from active pipeline runs, stored memory, and fallback sample set."""
    tdrs: List[TechnologyDecisionRecord] = []
    seen_ids = set()

    # 1. Collect from active in-memory pipeline runs
    for run_info in _runs.values():
        state = run_info.get("state")
        if state and "technology" in state.stage_results:
            tech_data = state.stage_results["technology"]
            raw_recs = tech_data.get("recommendations", []) or tech_data.get("technology_decisions", [])
            for raw_tdr in raw_recs:
                try:
                    tdr = TechnologyDecisionRecord.model_validate(raw_tdr)
                    if tdr.metadata.tdr_id not in seen_ids:
                        seen_ids.add(tdr.metadata.tdr_id)
                        tdrs.append(tdr)
                except Exception as err:
                    logger.warning(f"Skipping malformed TDR: {err}")

    # 2. Collect from fallback sample set if no active runs yielded TDRs
    if not tdrs:
        for tdr in SAMPLE_TDRS:
            if tdr.metadata.tdr_id not in seen_ids:
                seen_ids.add(tdr.metadata.tdr_id)
                tdrs.append(tdr)

    return tdrs


@router.get("/technology", response_model=List[Dict[str, Any]])
async def list_technologies(
    category: Optional[str] = Query(None, description="Filter by category e.g. BACKEND, DATABASE, CACHE"),
    priority: Optional[str] = Query(None, description="Filter by priority e.g. CRITICAL, HIGH, MEDIUM, LOW"),
    search: Optional[str] = Query(None, description="Free text search query"),
) -> List[Dict[str, Any]]:
    """List all Technology Decision Records with optional filtering."""
    tdrs = _collect_all_tdrs()
    results = []

    for tdr in tdrs:
        # Category filter
        if category and tdr.category.value.upper() != category.upper():
            continue

        # Priority filter
        if priority and tdr.priority.value.upper() != priority.upper():
            continue

        # Search filter
        if search:
            q = search.strip().lower()
            text_haystack = f"{tdr.recommendation.recommended_name} {tdr.category} {tdr.recommendation.rationale}".lower()
            if q not in text_haystack:
                continue

        results.append(tdr.model_dump())

    return results


@router.get("/technology/{tdr_id}", response_model=Dict[str, Any])
async def get_technology_by_id(tdr_id: str) -> Dict[str, Any]:
    """Get detailed Technology Decision Record by tdr_id or tdr_number."""
    tdrs = _collect_all_tdrs()

    for tdr in tdrs:
        if (
            tdr.metadata.tdr_id == tdr_id
            or str(tdr.tdr_number) == tdr_id
            or f"TDR-{tdr.tdr_number}" == tdr_id.upper()
            or f"TDR-00{tdr.tdr_number}" == tdr_id.upper()
            or f"TDR-0{tdr.tdr_number}" == tdr_id.upper()
        ):
            return tdr.model_dump()

    raise HTTPException(status_code=404, detail=f"TDR with ID '{tdr_id}' not found.")
