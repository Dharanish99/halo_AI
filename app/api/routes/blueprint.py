"""Project Blueprint REST routes.

GET /api/v1/blueprint                 — Fetch current synthesized Project Blueprint.
GET /api/v1/blueprint/export/markdown  — Export full Blueprint as downloadable Markdown.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Response
from loguru import logger

from app.api.routes.pipeline import _runs
from app.memory.storage import MemoryStorage
from app.blueprint.models import (
    ProjectBlueprint,
    BlueprintMetadata,
    BlueprintSection,
    SectionType,
)

router = APIRouter()
_storage = MemoryStorage()

# Sample default Blueprint for showcase when no active pipeline run has executed yet
SAMPLE_BLUEPRINT = ProjectBlueprint(
    metadata=BlueprintMetadata(
        blueprint_id="bp-sample-001",
        analysis_id="sample-analysis-001",
        plan_id="sample-plan-001",
        decision_set_id="sample-dec-001",
        technology_set_id="sample-tech-001",
        blueprint_version="1.0.0",
    ),
    executive_summary="""Halo Studio is an enterprise-grade AI Architecture Platform designed for automated software design synthesis, deterministic quality validation, and cross-project knowledge persistence.

This blueprint synthesizes validated requirements, C4 component architecture, ADRs, technology recommendations, and reflection analysis into a single unified engineering specification.""",
    blueprint_completeness=1.0,
    overall_confidence=0.96,
    sections=[
        BlueprintSection(
            section_type=SectionType.EXECUTIVE_SUMMARY,
            title="1. Executive Summary",
            content="""### High-Level Architectural Vision
Halo Studio provides software engineering teams with an automated, explainable Architecture Decision Engine and Technology Selection system. By leveraging decoupled Capability facades and persistent Knowledge Graphs, Halo enforces strict traceability between business requirements, quality attributes, and concrete implementation choices.""",
            source_artifacts=["ProjectContext", "ArchitecturalPlan"],
            traceability=["REQ-FUNC-001", "REQ-NFUNC-002"],
            confidence=0.98,
        ),
        BlueprintSection(
            section_type=SectionType.ARCHITECTURE_OVERVIEW,
            title="2. System Architecture & C4 Model",
            content="""### System Topology
The platform adopts an **Event-Driven Microservices Architecture (EDA)** with asynchronous message passing over high-throughput broker channels.

```
[ Client / IDE ] ──(JSON-RPC / REST)──> [ API Gateway / MCP Server ]
                                                   │
                                     [ Capability Facade Engine ]
                                                   │
        ┌───────────────────┬──────────────────────┼────────────────────┐
        ▼                   ▼                      ▼                    ▼
 [ Understanding ]  [ Planning Engine ]   [ Decision Engine ]  [ Tech Selection ]
        │                   │                      │                    │
        └───────────────────┴──────────────────────┴────────────────────┘
                                                   │
                                       [ Persistent Memory Graph ]
```

#### Primary System Layers
1. **Transport Layer**: Stdio MCP (Model Context Protocol JSON-RPC 2.0) & FastAPI REST routes.
2. **Capability Engine**: Facade routing requests cleanly across core domain engines.
3. **Core Intelligence Engines**: Understanding, Planning, Decisions, Technology, Blueprint & Reflection.
4. **Persistence Layer**: JSON storage engine + Graph database for cross-project memory.""",
            source_artifacts=["ArchitecturalPlan", "ArchitectureDecisionSet"],
            traceability=["ADR-001", "ADR-002"],
            confidence=0.96,
        ),
        BlueprintSection(
            section_type=SectionType.ARCHITECTURAL_DECISIONS,
            title="3. Key Architectural Decision Records (ADRs)",
            content="""### Traceable ADR Summary

| ADR # | Category | Decision Statement | Intent | Status |
|---|---|---|---|---|
| **ADR-001** | STRUCTURE | Asynchronous Pub/Sub Event Backbone for microservices | Scalability & Low Latency | ACCEPTED |
| **ADR-002** | DATA | CQRS with denormalized read document projections | Read Performance & Auditability | ACCEPTED |
| **ADR-003** | SECURITY | Zero-Trust mTLS & OAuth 2.0 / OIDC Identity Broker | Security & SOC2 Compliance | ACCEPTED |

*Every architectural choice is backed by evaluated alternatives, pros/cons, and suitability scores.*""",
            source_artifacts=["ArchitectureDecisionSet"],
            traceability=["ADR-001", "ADR-002", "ADR-003"],
            confidence=0.95,
        ),
        BlueprintSection(
            section_type=SectionType.TECHNOLOGY_STACK,
            title="4. Concrete Technology Recommendations",
            content="""### Stack Selection Matrix

- **Backend Framework**: **FastAPI** (Current LTS `v0.110.0+`) — Native ASGI async concurrency, automatic Pydantic v2 OpenAPI schema validation, <15ms response latency.
- **Primary Database**: **PostgreSQL 16 with pgvector** — ACID compliance, JSONB document projections, native HNSW vector similarity search.
- **Caching Layer**: **Redis 7.2 Stack** — Microsecond key-value caching, rate limiting counters, pub/sub channels.
- **Frontend Framework**: **Next.js 16 (App Router)** — TypeScript, Tailwind CSS v4, React Query, Zustand state management.
- **Observability**: **OpenTelemetry & Prometheus** — Distributed event tracing and native system metrics.""",
            source_artifacts=["TechnologyDecisionSet"],
            traceability=["TDR-001", "TDR-002", "TDR-003"],
            confidence=0.94,
        ),
        BlueprintSection(
            section_type=SectionType.SECURITY_STRATEGY,
            title="5. Security & Compliance Strategy",
            content="""### Zero-Trust & Defense-in-Depth

1. **Perimeter Authentication**: OAuth 2.0 / OIDC JWT token validation at API Gateway boundary.
2. **Service-to-Service Encryption**: Mutual TLS (mTLS) with short-lived X.509 certificate rotation via Service Mesh.
3. **Data Security**: AES-256 encryption at rest; TLS 1.3 in transit; strict Row-Level Security (RLS) in database.
4. **Audit Logging**: Immutable event log tracking every administrative operation and data mutation.""",
            source_artifacts=["ArchitecturalPlan", "ArchitectureDecisionSet"],
            traceability=["REQ-SEC-001", "ADR-003"],
            confidence=0.97,
        ),
        BlueprintSection(
            section_type=SectionType.DEPLOYMENT_STRATEGY,
            title="6. Deployment & Infrastructure Strategy",
            content="""### Cloud-Native Deployment Pipeline

- **Containerization**: OCI-compliant multi-stage Docker container builds.
- **Orchestration**: Kubernetes / Helm charts with Horizontal Pod Autoscaling (HPA) based on CPU and event queue depth.
- **CI/CD Automation**: GitHub Actions workflow executing unit tests, security SAST scanning, and blue/green rolling deployments.""",
            source_artifacts=["TechnologyDecisionSet", "ArchitecturalPlan"],
            traceability=["TDR-001", "TDR-002"],
            confidence=0.95,
        ),
    ],
)


def _collect_current_blueprint() -> ProjectBlueprint:
    """Collect current blueprint from active pipeline runs or fallback sample blueprint."""
    # Check active pipeline runs in reverse order (most recent first)
    for run_info in reversed(list(_runs.values())):
        state = run_info.get("state")
        if state and "blueprint" in state.stage_results:
            bp_data = state.stage_results["blueprint"]
            try:
                bp = ProjectBlueprint.model_validate(bp_data)
                if bp.sections:
                    return bp
            except Exception as err:
                logger.warning(f"Failed to validate blueprint from run {state.run_id}: {err}")

    return SAMPLE_BLUEPRINT


@router.get("/blueprint", response_model=Dict[str, Any])
async def get_blueprint() -> Dict[str, Any]:
    """Fetch synthesized Project Blueprint."""
    bp = _collect_current_blueprint()
    return bp.model_dump()


@router.get("/blueprint/export/markdown")
async def export_blueprint_markdown() -> Response:
    """Export full Project Blueprint as downloadable Markdown file."""
    bp = _collect_current_blueprint()

    md_lines = [
        f"# Project Implementation Blueprint — v{bp.metadata.blueprint_version}",
        f"**Blueprint ID:** `{bp.metadata.blueprint_id}`  ",
        f"**Completeness:** `{Math_round(bp.blueprint_completeness * 100)}%` | **Confidence:** `{Math_round(bp.overall_confidence * 100)}%`  ",
        "\n---\n",
        "## Executive Summary",
        bp.executive_summary,
        "\n---\n",
    ] if hasattr(bp, "executive_summary") else []

    for s in bp.sections:
        md_lines.append(f"\n## {s.title}\n")
        md_lines.append(s.content)
        if s.traceability:
            md_lines.append(f"\n*Traceability:* {', '.join([f'`{t}`' for t in s.traceability])}\n")

    full_md = "\n".join(md_lines)
    return Response(
        content=full_md,
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="project_blueprint_{bp.metadata.blueprint_id[:8]}.md"'},
    )


def Math_round(val: float) -> int:
    return round(val)
