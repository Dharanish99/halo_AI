"""ArchitecturePlanner transforming validated ProjectContext into ArchitecturalPlan."""

import json
import time
from typing import Optional
from loguru import logger

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.understanding.models import ProjectContext, ReadinessStatus
from app.planning.models import (
    DraftArchitecturalPlan,
    ArchitecturalPlan,
    PlanMetadata,
    PlanningResult,
    ArchitectureStyle,
    Subsystem,
    QualityAttribute,
    Boundary,
    IntegrationPoint,
    ArchitecturalGoal,
    OpenDecision,
    ReasoningTrace,
    ArchitecturalRisk,
    RiskSeverity,
    UrgencyLevel,
)
from app.planning.validator import PlanValidator
from app.planning.prompts import SYSTEM_PLANNING_PROMPT, build_planning_prompt
from app.planning.exceptions import (
    IncompleteAnalysisError,
    InvalidPlanningResultError,
    PlanningValidationError,
)


class ArchitecturePlanner:
    """Planner reasoning about architecture capabilities, boundaries, and subsystems."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        validator: Optional[PlanValidator] = None,
    ) -> None:
        """Initialize ArchitecturePlanner with ModelRouter and PlanValidator."""
        self.router = router or ModelRouter()
        self.validator = validator or PlanValidator()
        logger.debug("Initialized ArchitecturePlanner.")

    def plan(
        self,
        context: ProjectContext,
        force: bool = False,
        analysis_id: str = "",
        parent_plan_id: Optional[str] = None,
    ) -> PlanningResult:
        """Transform a validated ProjectContext into an ArchitecturalPlan.

        Args:
            context: Validated ProjectContext from Milestone 03.
            force: If True, bypass ReadinessStatus.READY requirement.
            analysis_id: Originating analysis ID string.
            parent_plan_id: Parent plan ID if iterating.

        Returns:
            PlanningResult: Validated architectural plan and execution metrics.

        Raises:
            IncompleteAnalysisError: If context readiness is not READY and force=False.
            InvalidPlanningResultError: If LLM returns unparseable or invalid JSON.
            PlanningValidationError: If plan fails validation checks.
        """
        # 1. Readiness Gate Enforcement
        if not force and context.overall_confidence < 0.70:
            logger.warning(f"Planning rejected: ProjectContext is not READY (Confidence: {context.overall_confidence})")
            raise IncompleteAnalysisError(
                f"Planning rejected: ProjectContext status is not READY (Confidence: {context.overall_confidence}). "
                "Resolve clarification questions using 'halo analyze' before planning."
            )

        logger.info(f"Starting Architecture Planning for project: '{context.title}'")
        start_time = time.perf_counter()

        # Serialize ProjectContext for prompt
        context_json = context.model_dump_json(indent=2)
        prompt_obj = Prompt(
            user_prompt=build_planning_prompt(context_json),
            system_prompt=SYSTEM_PLANNING_PROMPT,
            temperature=0.2,
        )

        # 2. Execute LLM call via ModelRouter (role=ModelRole.PLANNER)
        try:
            llm_response = self.router.generate(role=ModelRole.PLANNER, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during architecture planning: {err}")
            raise

        raw_output = llm_response.content.strip()

        # Clean markdown code blocks if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        # 3. Parse JSON into DraftArchitecturalPlan
        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON output during planning: {err}. Output snippet: {raw_output[:200]}")
            raise InvalidPlanningResultError(f"Planner LLM returned invalid JSON output: {err}") from err

        try:
            draft = self._parse_json_to_draft(raw_json)
        except Exception as err:
            logger.error(f"Failed to convert JSON to DraftArchitecturalPlan: {err}")
            raise InvalidPlanningResultError(f"LLM output violated DraftArchitecturalPlan schema: {err}") from err

        # 4. Construct PlanMetadata
        metadata = PlanMetadata(
            analysis_id=analysis_id,
            parent_plan_id=parent_plan_id,
            plan_version="1.0.0",
            planner_version="1.0.0",
        )

        # 5. Validate and promote Draft -> ArchitecturalPlan
        final_plan, completeness, confidence = self.validator.validate_and_promote(
            draft=draft,
            context=context,
            metadata=metadata,
        )

        duration = time.perf_counter() - start_time

        logger.info(
            f"Architecture Planning complete in {duration:.2f}s. "
            f"Style: {final_plan.architecture_style.value}, Completeness: {completeness}, Confidence: {confidence}, "
            f"Subsystems: {len(final_plan.major_subsystems)}, Open Decisions: {len(final_plan.open_decisions)}"
        )

        return PlanningResult(
            metadata=metadata,
            plan=final_plan,
            planning_completeness=completeness,
            planning_confidence=confidence,
            planning_duration_seconds=duration,
            model_used=llm_response.model,
            validation_passed=True,
        )

    def _parse_json_to_draft(self, data: dict) -> DraftArchitecturalPlan:
        """Parse raw dictionary into typed DraftArchitecturalPlan."""
        style_enum = ArchitectureStyle.from_str(data.get("architecture_style", "Modular Monolith"))

        quality_attrs = [
            QualityAttribute(
                name=q.get("name", "Quality"),
                priority=q.get("priority", 1),
                rationale=q.get("rationale", ""),
            )
            for q in data.get("quality_attributes", [])
            if isinstance(q, dict)
        ]

        goals = [
            ArchitecturalGoal(
                goal=g.get("goal", "Goal"),
                metric_or_target=g.get("metric_or_target", "Target"),
                requirement_refs=g.get("requirement_refs", []),
            )
            for g in data.get("architectural_goals", [])
            if isinstance(g, dict)
        ]

        boundaries = [
            Boundary(
                name=b.get("name", "Boundary"),
                boundary_type=b.get("boundary_type", "Internal"),
                description=b.get("description", ""),
            )
            for b in data.get("system_boundaries", [])
            if isinstance(b, dict)
        ]

        subsystems = [
            Subsystem(
                name=s.get("name", "Subsystem"),
                responsibility=s.get("responsibility", ""),
                key_capabilities=s.get("key_capabilities", []),
                requirement_refs=s.get("requirement_refs", []),
                interacting_subsystems=s.get("interacting_subsystems", []),
            )
            for s in data.get("major_subsystems", [])
            if isinstance(s, dict)
        ]

        integrations = [
            IntegrationPoint(
                target_system=i.get("target_system", "System"),
                purpose=i.get("purpose", ""),
                mechanism_category=i.get("mechanism_category", "HTTP/REST API"),
            )
            for i in data.get("integration_points", [])
            if isinstance(i, dict)
        ]

        open_decs = [
            OpenDecision(
                decision_area=o.get("decision_area", "Technology Area"),
                description=o.get("description", ""),
                urgency=UrgencyLevel(o.get("urgency", "HIGH").upper()) if o.get("urgency") in ("HIGH", "MEDIUM", "LOW") else UrgencyLevel.HIGH,
            )
            for o in data.get("open_decisions", [])
            if isinstance(o, dict)
        ]

        traces = [
            ReasoningTrace(
                decision_topic=t.get("decision_topic", "Topic"),
                reason=t.get("reason", ""),
                evidence=t.get("evidence", ""),
                requirement_refs=t.get("requirement_refs", []),
            )
            for t in data.get("reasoning_traces", [])
            if isinstance(t, dict)
        ]

        risks = [
            ArchitecturalRisk(
                risk=r.get("risk", "Risk"),
                severity=RiskSeverity(r.get("severity", "MEDIUM").upper()) if r.get("severity") in ("HIGH", "MEDIUM", "LOW") else RiskSeverity.MEDIUM,
                rationale=r.get("rationale", ""),
                mitigation=r.get("mitigation", ""),
            )
            for r in data.get("architectural_risks", [])
            if isinstance(r, dict)
        ]

        return DraftArchitecturalPlan(
            architecture_style=style_enum,
            style_reasoning=data.get("style_reasoning", ""),
            style_confidence=data.get("style_confidence", 0.85),
            quality_attributes=quality_attrs,
            architectural_goals=goals,
            system_boundaries=boundaries,
            major_subsystems=subsystems,
            external_dependencies=data.get("external_dependencies", []),
            integration_points=integrations,
            scalability_considerations=data.get("scalability_considerations", []),
            security_considerations=data.get("security_considerations", []),
            deployment_considerations=data.get("deployment_considerations", []),
            assumptions=data.get("assumptions", []),
            open_decisions=open_decs,
            reasoning_traces=traces,
            architectural_risks=risks,
        )
