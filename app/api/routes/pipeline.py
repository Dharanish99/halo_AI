"""Engineering Pipeline REST routes.

POST  /api/v1/pipeline/run          — Start a pipeline run (returns run_id immediately)
GET   /api/v1/pipeline/{run_id}/events — SSE stream of stage completion events
GET   /api/v1/pipeline/{run_id}     — Full run state (poll or inspect after stream)

Architecture:
  - All capability engine calls are synchronous and LLM-backed.
  - We run them in asyncio.get_event_loop().run_in_executor() to avoid blocking the event loop.
  - Each stage publishes a PipelineStageEvent to an asyncio.Queue; the SSE endpoint reads it.
  - Run state is stored in an in-memory dict (process lifetime only).
"""

import asyncio
import json
import uuid
import time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Any, AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from loguru import logger

from app.api.schemas import (
    PipelineRunRequest,
    PipelineRunResponse,
    PipelineStartResponse,
    PipelineStageEvent,
)
from app.capabilities import HaloCapabilityEngine

router = APIRouter()

# ─── Shared thread pool (LLM calls are blocking) ──────────────────────────────
_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="pipeline")

# ─── In-memory run registry ───────────────────────────────────────────────────
# key: run_id → {"state": PipelineRunResponse, "queue": asyncio.Queue}
_runs: Dict[str, Dict[str, Any]] = {}

# Shared capability engine — constructed once per process
_engine = HaloCapabilityEngine()

# ─── Stage definitions ────────────────────────────────────────────────────────
STAGES = [
    "analyze",
    "plan",
    "decide",
    "technology",
    "blueprint",
    "reflect",
    "memory",
]

STAGE_LABELS = {
    "analyze":    "Project Analysis",
    "plan":       "Architecture Planning",
    "decide":     "Architecture Decisions",
    "technology": "Technology Selection",
    "blueprint":  "Blueprint Generation",
    "reflect":    "Design Reflection",
    "memory":     "Engineering Memory",
}


def _summarise_analyze(data: Dict[str, Any]) -> str:
    name = data.get("project_name") or data.get("name") or ""
    domain = data.get("domain") or ""
    reqs = data.get("functional_requirements") or []
    return f"{name} — {domain} · {len(reqs)} functional requirements"


def _summarise_plan(data: Dict[str, Any]) -> str:
    patterns = data.get("architecture_patterns") or []
    layers = data.get("system_layers") or data.get("layers") or []
    return f"{len(patterns)} patterns · {len(layers)} system layers"


def _summarise_decide(data: Dict[str, Any]) -> str:
    decisions = data.get("decisions") or []
    critical = [d for d in decisions if isinstance(d, dict) and d.get("priority") in ("CRITICAL", "HIGH")]
    return f"{len(decisions)} ADRs · {len(critical)} critical/high priority"


def _summarise_technology(data: Dict[str, Any]) -> str:
    decisions = data.get("technology_decisions") or data.get("decisions") or []
    return f"{len(decisions)} technology decisions"


def _summarise_blueprint(data: Dict[str, Any]) -> str:
    sections = data.get("sections") or []
    return f"{len(sections)} blueprint sections"


def _summarise_reflect(data: Dict[str, Any]) -> str:
    score = data.get("overall_quality_score") or data.get("quality_score") or 0
    findings = data.get("findings") or data.get("observations") or []
    return f"Quality score {score:.2f} · {len(findings)} findings"


def _summarise_memory(data: Dict[str, Any]) -> str:
    nodes = data.get("new_nodes_count") or 0
    edges = data.get("new_edges_count") or 0
    return f"+{nodes} nodes · +{edges} edges added to Knowledge Graph"


STAGE_SUMMARISERS = {
    "analyze":    _summarise_analyze,
    "plan":       _summarise_plan,
    "decide":     _summarise_decide,
    "technology": _summarise_technology,
    "blueprint":  _summarise_blueprint,
    "reflect":    _summarise_reflect,
    "memory":     _summarise_memory,
}


# ─── Pipeline executor (runs in thread pool) ──────────────────────────────────

def _run_pipeline_sync(run_id: str, idea: str, session_id: str, loop: asyncio.AbstractEventLoop, force: bool = True) -> None:
    """Execute all 7 pipeline stages sequentially. Posts SSE events to the run's queue."""
    queue: asyncio.Queue = _runs[run_id]["queue"]
    state: PipelineRunResponse = _runs[run_id]["state"]

    def _emit(event: PipelineStageEvent) -> None:
        """Thread-safe queue push into the asyncio event loop."""
        try:
            if not loop.is_closed():
                loop.call_soon_threadsafe(queue.put_nowait, event)
        except Exception as err:
            logger.debug(f"Event emission skipped: {err}")

    def _push_sentinel() -> None:
        try:
            if not loop.is_closed():
                loop.call_soon_threadsafe(queue.put_nowait, None)
        except Exception:
            pass

    artifacts: Dict[str, Dict[str, Any]] = {}

    def _stage_running(stage: str, idx: int) -> None:
        state.current_stage = stage
        _emit(PipelineStageEvent(run_id=run_id, stage=stage, stage_index=idx, status="running"))

    def _stage_done(stage: str, idx: int, cap_resp: Any, t0: float) -> None:
        dur = time.perf_counter() - t0
        data = cap_resp.result_data
        artifacts[stage] = data
        summary = STAGE_SUMMARISERS[stage](data)
        state.stages_completed.append(stage)
        state.stage_results[stage] = data
        state.stage_durations[stage] = round(dur, 3)
        state.stage_summaries[stage] = summary
        state.provenance[stage] = cap_resp.provenance
        _emit(PipelineStageEvent(
            run_id=run_id, stage=stage, stage_index=idx,
            status="success", duration_seconds=dur,
            provenance=cap_resp.provenance, summary=summary,
        ))

    def _stage_error(stage: str, idx: int, err: Exception) -> None:
        state.status = "error"
        state.error = f"Stage '{stage}' failed: {err}"
        _emit(PipelineStageEvent(run_id=run_id, stage=stage, stage_index=idx, status="error", error=str(err)))
        _push_sentinel()

    global_start = time.perf_counter()
    state.status = "running"

    try:
        # 1. Analyze
        _stage_running("analyze", 0)
        t0 = time.perf_counter()
        resp = _engine.analyze_project(idea=idea, session_id=session_id)
        _stage_done("analyze", 0, resp, t0)

        # 2. Plan
        _stage_running("plan", 1)
        t0 = time.perf_counter()
        resp = _engine.plan_architecture(context_dict=artifacts["analyze"], force=force, session_id=session_id)
        _stage_done("plan", 1, resp, t0)

        # 3. Decide
        _stage_running("decide", 2)
        t0 = time.perf_counter()
        resp = _engine.make_architecture_decisions(plan_dict=artifacts["plan"], force=force, session_id=session_id)
        _stage_done("decide", 2, resp, t0)

        # 4. Technology
        _stage_running("technology", 3)
        t0 = time.perf_counter()
        resp = _engine.select_technologies(decision_set_dict=artifacts["decide"], force=force, session_id=session_id)
        _stage_done("technology", 3, resp, t0)

        # 5. Blueprint
        _stage_running("blueprint", 4)
        t0 = time.perf_counter()
        resp = _engine.generate_blueprint(
            context_dict=artifacts["analyze"],
            plan_dict=artifacts["plan"],
            decision_set_dict=artifacts["decide"],
            tech_set_dict=artifacts["technology"],
            session_id=session_id,
        )
        _stage_done("blueprint", 4, resp, t0)

        # 6. Reflect
        _stage_running("reflect", 5)
        t0 = time.perf_counter()
        resp = _engine.review_blueprint(
            context_dict=artifacts["analyze"],
            plan_dict=artifacts["plan"],
            decision_set_dict=artifacts["decide"],
            tech_set_dict=artifacts["technology"],
            blueprint_dict=artifacts["blueprint"],
            session_id=session_id,
        )
        _stage_done("reflect", 5, resp, t0)

        # 7. Memory
        _stage_running("memory", 6)
        t0 = time.perf_counter()
        resp = _engine.update_memory(
            context_dict=artifacts["analyze"],
            plan_dict=artifacts["plan"],
            decision_set_dict=artifacts["decide"],
            tech_set_dict=artifacts["technology"],
            blueprint_dict=artifacts["blueprint"],
            report_dict=artifacts["reflect"],
            session_id=session_id,
        )
        _stage_done("memory", 6, resp, t0)

        state.status = "complete"
        state.current_stage = None
        state.total_duration_seconds = round(time.perf_counter() - global_start, 2)
        state.completed_at = datetime.now(timezone.utc).isoformat()

    except Exception as exc:
        logger.error(f"Pipeline run {run_id} failed: {exc}")
        stage_idx = len(state.stages_completed)
        failed_stage = STAGES[stage_idx] if stage_idx < len(STAGES) else "unknown"
        _stage_error(failed_stage, stage_idx, exc)
        return

    # Send sentinel to close SSE stream
    _push_sentinel()


# ─── Routes ───────────────────────────────────────────────────────────────────

@router.post("/pipeline/run", response_model=PipelineStartResponse, status_code=202)
async def start_pipeline(body: PipelineRunRequest) -> PipelineStartResponse:
    """Start a new Engineering Pipeline run. Returns a run_id immediately."""
    run_id = str(uuid.uuid4())
    session_id = body.session_id or run_id

    state = PipelineRunResponse(
        run_id=run_id,
        idea=body.idea,
        status="pending",
        created_at=datetime.now(timezone.utc).isoformat(),
    )

    loop = asyncio.get_event_loop()
    queue: asyncio.Queue[Any] = asyncio.Queue()
    _runs[run_id] = {"state": state, "queue": queue}

    # Launch pipeline in thread pool
    loop.run_in_executor(
        _executor,
        _run_pipeline_sync,
        run_id, body.idea, session_id, loop, body.force,
    )

    logger.info(f"Pipeline run started: {run_id}")
    return PipelineStartResponse(run_id=run_id)


@router.get("/pipeline/{run_id}/events")
async def pipeline_events(run_id: str) -> StreamingResponse:
    """SSE endpoint — stream stage events as they complete."""
    if run_id not in _runs:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")

    queue: asyncio.Queue = _runs[run_id]["queue"]

    async def _generator() -> AsyncGenerator[str, None]:
        # Send a keep-alive comment immediately
        yield ": connected\n\n"

        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=120)
            except asyncio.TimeoutError:
                yield ": keepalive\n\n"
                continue

            if event is None:
                # Sentinel — pipeline finished or errored
                yield "event: done\ndata: {}\n\n"
                break

            payload = json.dumps(event.model_dump())
            yield f"event: stage\ndata: {payload}\n\n"

    return StreamingResponse(
        _generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "http://localhost:3000",
        },
    )


@router.get("/pipeline/{run_id}", response_model=PipelineRunResponse)
async def get_pipeline_run(run_id: str) -> PipelineRunResponse:
    """Return the full state of a pipeline run."""
    if run_id not in _runs:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    return _runs[run_id]["state"]


@router.get("/pipeline", response_model=list)
async def list_pipeline_runs() -> list:
    """List all pipeline runs (most recent first)."""
    return [
        {"run_id": r, "status": _runs[r]["state"].status, "idea": _runs[r]["state"].idea[:80]}
        for r in reversed(list(_runs.keys()))
    ]
