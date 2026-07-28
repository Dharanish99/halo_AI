"""PlanValidator promoting DraftArchitecturalPlan to ArchitecturalPlan with deterministic completeness metrics."""

from typing import Tuple
from loguru import logger

from app.understanding.models import ProjectContext
from app.planning.models import (
    DraftArchitecturalPlan,
    ArchitecturalPlan,
    PlanMetadata,
)
from app.planning.exceptions import PlanningValidationError


class PlanValidator:
    """Validator evaluating requirement coverage, calculating completeness, and promoting plan drafts."""

    def validate_and_promote(
        self,
        draft: DraftArchitecturalPlan,
        context: ProjectContext,
        metadata: PlanMetadata,
    ) -> Tuple[ArchitecturalPlan, float, float]:
        """Validate a DraftArchitecturalPlan, calculate deterministic completeness, and promote to ArchitecturalPlan.

        Args:
            draft: Unvalidated draft produced by LLM.
            context: Validated ProjectContext from Milestone 03.
            metadata: PlanMetadata instance.

        Returns:
            Tuple[ArchitecturalPlan, float, float]: Finalized plan, completeness score, and confidence score.

        Raises:
            PlanningValidationError: If draft fails fundamental structural checks.
        """
        if not draft.major_subsystems or len(draft.major_subsystems) < 2:
            raise PlanningValidationError("Draft plan must define at least 2 major subsystems.")

        if not draft.open_decisions:
            logger.warning("Draft plan contains no open decision areas for Milestone 05.")

        # 1. Calculate deterministic planning completeness (Requirement & Constraint Coverage)
        all_req_titles = [r.title.strip().lower() for r in context.functional_requirements + context.non_functional_requirements]
        total_reqs = len(all_req_titles)

        referenced_req_refs = set()

        for sub in draft.major_subsystems:
            for ref in sub.requirement_refs:
                referenced_req_refs.add(ref.strip().lower())

        for goal in draft.architectural_goals:
            for ref in goal.requirement_refs:
                referenced_req_refs.add(ref.strip().lower())

        for trace in draft.reasoning_traces:
            for ref in trace.requirement_refs:
                referenced_req_refs.add(ref.strip().lower())

        if total_reqs > 0:
            req_coverage = min(1.0, len(referenced_req_refs) / total_reqs)
        else:
            req_coverage = 1.0

        # Subsystem & Boundary structure score
        subsystem_score = min(1.0, len(draft.major_subsystems) / 3.0)
        risk_score = 1.0 if draft.architectural_risks else 0.7

        completeness = round(0.50 * req_coverage + 0.30 * subsystem_score + 0.20 * risk_score, 2)
        completeness = max(0.10, min(1.0, completeness))

        # 2. Calculate overall planning confidence
        confidence = round(0.60 * draft.style_confidence + 0.40 * completeness, 2)
        confidence = max(0.10, min(0.98, confidence))

        logger.info(f"Validated plan: Completeness={completeness}, Confidence={confidence}, Subsystems={len(draft.major_subsystems)}")

        # 3. Promote to ArchitecturalPlan
        final_plan = ArchitecturalPlan(
            metadata=metadata,
            planning_completeness=completeness,
            planning_confidence=confidence,
            architecture_style=draft.architecture_style,
            style_reasoning=draft.style_reasoning,
            style_confidence=draft.style_confidence,
            quality_attributes=draft.quality_attributes,
            architectural_goals=draft.architectural_goals,
            system_boundaries=draft.system_boundaries,
            major_subsystems=draft.major_subsystems,
            external_dependencies=draft.external_dependencies,
            integration_points=draft.integration_points,
            scalability_considerations=draft.scalability_considerations,
            security_considerations=draft.security_considerations,
            deployment_considerations=draft.deployment_considerations,
            assumptions=draft.assumptions,
            open_decisions=draft.open_decisions,
            reasoning_traces=draft.reasoning_traces,
            architectural_risks=draft.architectural_risks,
        )

        return final_plan, completeness, confidence
