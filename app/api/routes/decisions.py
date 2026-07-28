"""Architecture Decisions REST routes.

GET /api/v1/decisions           — List all Architecture Decision Records (ADRs) across pipeline runs & memory.
GET /api/v1/decisions/{adr_id}  — Fetch detailed ADR by decision_id or adr_number.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from loguru import logger

from app.api.routes.pipeline import _runs
from app.memory.storage import MemoryStorage
from app.decisions.models import (
    ArchitectureDecisionRecord,
    Alternative,
    TradeOffImpact,
    ADRMetadata,
    DecisionCategory,
    DecisionPriority,
    ADRStatus,
    ADRRelationship,
    RelationshipType,
)

router = APIRouter()
_storage = MemoryStorage()

# Sample default ADRs to showcase the Decision Engine when memory/pipeline is fresh
SAMPLE_ADRS: List[ArchitectureDecisionRecord] = [
    ArchitectureDecisionRecord(
        adr_number=1,
        metadata=ADRMetadata(
            decision_id="adr-001-structure",
            analysis_id="sample-analysis-001",
            plan_id="sample-plan-001",
        ),
        title="Event-Driven Microservices Architecture with Message Broker Pattern",
        category=DecisionCategory.STRUCTURE,
        priority=DecisionPriority.CRITICAL,
        decision_intent="Scalability & Loose Coupling",
        constraints_satisfied=[
            "Sub-100ms event processing latency under 50k req/sec load",
            "Zero downtime service deployments",
            "Independent team velocity and deployment autonomy",
        ],
        status=ADRStatus.ACCEPTED,
        context="The system requires real-time processing of high-frequency telemetry events while maintaining operational independence across distinct engineering domain teams.",
        decision="Adopt an Event-Driven Architecture (EDA) using asynchronous pub/sub channels for inter-service communication instead of synchronous REST HTTP chains.",
        rationale="Synchronous REST chains create temporal coupling, cascading failures, and high latency tail degradation. EDA provides backpressure buffer management and independent horizontal scaling.",
        selected_alternative="Asynchronous Pub/Sub Event Backbone",
        alternatives_considered=[
            Alternative(
                title="Monolithic Layered Architecture",
                description="Single unified codebase with in-memory method invocations.",
                pros=["Simplest initial development velocity", "Single deployment target", "No network serialization overhead"],
                cons=["Tight deployment coupling", "Scaling bottlenecks on CPU-bound modules", "Single point of failure"],
                suitability_score=0.42,
                reason_for_rejection="Does not satisfy requirement for independent team deployments or high-throughput burst buffer management.",
            ),
            Alternative(
                title="Synchronous REST Microservices",
                description="Decomposed services communicating via HTTP/REST endpoints.",
                pros=["Familiar mental model", "Simple request-response debugging"],
                cons=["Cascading network latency", "Temporal coupling during downstream outages", "Complex circuit breaker requirement"],
                suitability_score=0.65,
                reason_for_rejection="Risk of cascading failures during peak load traffic spikes.",
            ),
            Alternative(
                title="Asynchronous Pub/Sub Event Backbone",
                description="Services publish domain events to topic streams with persistent consumer groups.",
                pros=["Decoupled producers/consumers", "Built-in queue backpressure", "High event replayability for audit & debugging"],
                cons=["Eventual consistency delay", "Requires distributed tracing for event correlation"],
                suitability_score=0.94,
                reason_for_rejection=None,
            ),
        ],
        tradeoffs=TradeOffImpact(
            benefits=["Zero temporal coupling between domain services", "Elastic scaling of event consumers"],
            costs=["Requires eventual consistency domain modeling", "Increased operational complexity for message brokers"],
            complexity_impact="High",
            maintainability_impact="Positive",
            scalability_impact="High Positive",
            operational_impact="Moderate",
        ),
        requirement_refs=["REQ-FUNC-001", "REQ-NFUNC-004"],
        related_subsystems=["Ingestion Engine", "Telemetry Processor", "Notification Worker"],
        risks_addressed=["RISK-001: Cascading Failure under Traffic Spikes", "RISK-003: Deployment Bottlenecks"],
        relationships=[
            ADRRelationship(
                target_adr_id="adr-002-data",
                relationship_type=RelationshipType.COMPLEMENTS,
                description="Complements CQRS event sourcing data model.",
            ),
        ],
        confidence=0.92,
    ),
    ArchitectureDecisionRecord(
        adr_number=2,
        metadata=ADRMetadata(
            decision_id="adr-002-data",
            analysis_id="sample-analysis-001",
            plan_id="sample-plan-001",
        ),
        title="CQRS & Read-Optimized Document Projection Pattern",
        category=DecisionCategory.DATA,
        priority=DecisionPriority.HIGH,
        decision_intent="Read Performance & Immutable Auditability",
        constraints_satisfied=[
            "Sub-20ms dashboard query latency for complex aggregated metrics",
            "Immutable audit log compliance requirement",
        ],
        status=ADRStatus.ACCEPTED,
        context="Read traffic outpaces write traffic by 20:1. Complex relational join queries on transactional tables were causing lock contention.",
        decision="Separate the Write model (normalized transactional store) from the Read model (denormalized materialised document store) using CQRS.",
        rationale="Decoupling read projections allows optimizing database indexes independently for query speed without slowing down write ingestion transactions.",
        selected_alternative="Command Query Responsibility Segregation (CQRS)",
        alternatives_considered=[
            Alternative(
                title="Unified Relational Database with Read Replicas",
                description="Single RDBMS with write master and multiple read replicas.",
                pros=["Single schema definition", "ACID transactions everywhere"],
                cons=["Complex joins still slow down queries", "Schema evolution requires lock migration"],
                suitability_score=0.58,
                reason_for_rejection="Relational joins on 100M+ rows exceed 200ms threshold even on read replicas.",
            ),
            Alternative(
                title="Command Query Responsibility Segregation (CQRS)",
                description="Write side emits events; dedicated read projection workers update NoSQL read views.",
                pros=["Blazing fast read queries (<10ms)", "Independent scaling of write/read infrastructure"],
                cons=["Eventual consistency gap (100-300ms)", "Dual schema maintenance"],
                suitability_score=0.89,
                reason_for_rejection=None,
            ),
        ],
        tradeoffs=TradeOffImpact(
            benefits=["Read latency reduced from 220ms to 12ms", "Zero lock contention on write transactions"],
            costs=["Short replication lag between write and read projections"],
            complexity_impact="Moderate",
            maintainability_impact="Positive",
            scalability_impact="High Positive",
            operational_impact="Moderate",
        ),
        requirement_refs=["REQ-NFUNC-001", "REQ-DATA-002"],
        related_subsystems=["Query Service", "Projection Worker", "Transactional Core"],
        risks_addressed=["RISK-002: Database Lock Contention"],
        relationships=[
            ADRRelationship(
                target_adr_id="adr-001-structure",
                relationship_type=RelationshipType.DEPENDS_ON,
                description="Requires event broker for projection updates.",
            ),
        ],
        confidence=0.88,
    ),
    ArchitectureDecisionRecord(
        adr_number=3,
        metadata=ADRMetadata(
            decision_id="adr-003-security",
            analysis_id="sample-analysis-001",
            plan_id="sample-plan-001",
        ),
        title="Zero-Trust Architecture with OAuth 2.0 / OIDC & Mutual TLS",
        category=DecisionCategory.SECURITY,
        priority=DecisionPriority.CRITICAL,
        decision_intent="Security & Regulatory Compliance",
        constraints_satisfied=[
            "SOC2 Type II and ISO 27001 security compliance",
            "Strict perimeter and internal service-to-service authentication",
        ],
        status=ADRStatus.ACCEPTED,
        context="All internal communications must be authenticated and encrypted to prevent lateral movement in the event of perimeter breach.",
        decision="Enforce Zero-Trust security model with mTLS for service-to-service calls and OAuth 2.0 / OIDC with JWT tokens for user authorization.",
        rationale="Eliminates reliance on soft inner network perimeters and guarantees cryptographically verifiable identity on every network packet.",
        selected_alternative="Zero-Trust mTLS & OAuth2 / OIDC",
        alternatives_considered=[
            Alternative(
                title="Perimeter Defense (API Gateway Security Only)",
                description="Secure API Gateway at edge; unauthenticated plain HTTP internally.",
                pros=["Simple internal service calls", "No TLS certificate management overhead"],
                cons=["Vulnerable to lateral attacks", "Fails SOC2 Type II compliance audit"],
                suitability_score=0.35,
                reason_for_rejection="Violates mandatory security compliance requirements.",
            ),
            Alternative(
                title="Zero-Trust mTLS & OAuth2 / OIDC",
                description="mTLS service mesh certificates + OAuth 2.0 JWT bearer token verification.",
                pros=["Cryptographic identity verification on every call", "Automated cert rotation via Mesh control plane"],
                cons=["Slight CPU overhead for TLS handshakes (<2%)"],
                suitability_score=0.95,
                reason_for_rejection=None,
            ),
        ],
        tradeoffs=TradeOffImpact(
            benefits=["Complete isolation against internal lateral breach", "Audit trail for every service request"],
            costs=["Certificate lifecycle management setup"],
            complexity_impact="Moderate",
            maintainability_impact="Positive",
            scalability_impact="Neutral",
            operational_impact="Low (automated by Mesh)",
        ),
        requirement_refs=["REQ-SEC-001", "REQ-SEC-002"],
        related_subsystems=["API Gateway", "Identity Provider", "Service Mesh"],
        risks_addressed=["RISK-005: Unauthorized Lateral Movement"],
        relationships=[],
        confidence=0.96,
    ),
]


def _collect_all_adrs() -> List[ArchitectureDecisionRecord]:
    """Collect all ADRs from active pipeline runs, stored memory, and fallback sample set."""
    adrs: List[ArchitectureDecisionRecord] = []
    seen_ids = set()

    # 1. Collect from active in-memory pipeline runs
    for run_info in _runs.values():
        state = run_info.get("state")
        if state and "decisions" in state.stage_results:
            dec_data = state.stage_results["decisions"]
            raw_decisions = dec_data.get("decisions", [])
            for raw_adr in raw_decisions:
                try:
                    adr = ArchitectureDecisionRecord.model_validate(raw_adr)
                    if adr.metadata.decision_id not in seen_ids:
                        seen_ids.add(adr.metadata.decision_id)
                        adrs.append(adr)
                except Exception as err:
                    logger.warning(f"Skipping malformed ADR: {err}")

    # 2. Collect from fallback sample set if no active runs yielded ADRs
    if not adrs:
        for adr in SAMPLE_ADRS:
            if adr.metadata.decision_id not in seen_ids:
                seen_ids.add(adr.metadata.decision_id)
                adrs.append(adr)

    return adrs


@router.get("/decisions", response_model=List[Dict[str, Any]])
async def list_decisions(
    category: Optional[str] = Query(None, description="Filter by category e.g. STRUCTURE, DATA, SECURITY"),
    priority: Optional[str] = Query(None, description="Filter by priority e.g. CRITICAL, HIGH, MEDIUM, LOW"),
    search: Optional[str] = Query(None, description="Free text search query"),
) -> List[Dict[str, Any]]:
    """List all Architecture Decision Records with optional filtering."""
    adrs = _collect_all_adrs()
    results = []

    for adr in adrs:
        # Category filter
        if category and adr.category.value.upper() != category.upper():
            continue

        # Priority filter
        if priority and adr.priority.value.upper() != priority.upper():
            continue

        # Search filter
        if search:
            q = search.strip().lower()
            text_haystack = f"{adr.title} {adr.context} {adr.decision} {adr.decision_intent} {adr.rationale}".lower()
            if q not in text_haystack:
                continue

        results.append(adr.model_dump())

    return results


@router.get("/decisions/{adr_id}", response_model=Dict[str, Any])
async def get_decision_by_id(adr_id: str) -> Dict[str, Any]:
    """Get detailed Architecture Decision Record by decision_id or adr_number."""
    adrs = _collect_all_adrs()

    for adr in adrs:
        if (
            adr.metadata.decision_id == adr_id
            or str(adr.adr_number) == adr_id
            or f"ADR-{adr.adr_number}" == adr_id.upper()
            or f"ADR-00{adr.adr_number}" == adr_id.upper()
            or f"ADR-0{adr.adr_number}" == adr_id.upper()
        ):
            return adr.model_dump()

    raise HTTPException(status_code=404, detail=f"ADR with ID '{adr_id}' not found.")
