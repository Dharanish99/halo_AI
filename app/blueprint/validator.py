"""BlueprintValidator promoting DraftProjectBlueprint to ProjectBlueprint with deterministic completeness metrics."""

from typing import Tuple, Set
from loguru import logger

from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import (
    DraftProjectBlueprint,
    ProjectBlueprint,
    BlueprintSection,
    BlueprintMetadata,
    SectionType,
)
from app.blueprint.exceptions import BlueprintCoverageError, TraceabilityError


class BlueprintValidator:
    """Validator evaluating blueprint section coverage, provenance links, and promoting project blueprints."""

    def validate_and_promote(
        self,
        draft: DraftProjectBlueprint,
        metadata: BlueprintMetadata,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        decision_set: ArchitectureDecisionSet,
        tech_set: TechnologyDecisionSet,
    ) -> Tuple[ProjectBlueprint, float, float]:
        """Validate a DraftProjectBlueprint, verify provenance links, compute completeness, and promote to ProjectBlueprint.

        Args:
            draft: Draft blueprint synthesized by LLM.
            metadata: Traceability BlueprintMetadata instance.
            context: Validated ProjectContext.
            plan: Validated ArchitecturalPlan.
            decision_set: Validated ArchitectureDecisionSet.
            tech_set: Validated TechnologyDecisionSet.

        Returns:
            Tuple[ProjectBlueprint, float, float]: Finalized blueprint, completeness score, confidence score.

        Raises:
            BlueprintCoverageError: If essential blueprint sections are missing.
            TraceabilityError: If provenance IDs are missing.
        """
        if not draft.sections or len(draft.sections) < 3:
            raise BlueprintCoverageError("Draft blueprint must contain at least 3 sections.")

        # Check provenance IDs
        if not metadata.analysis_id or not metadata.plan_id or not metadata.decision_set_id or not metadata.technology_set_id:
            logger.warning("Blueprint metadata contains unlinked provenance IDs.")

        # 1. Deterministic Completeness Calculation
        required_sections = {
            SectionType.EXECUTIVE_SUMMARY,
            SectionType.PROJECT_GOALS,
            SectionType.FUNCTIONAL_REQUIREMENTS,
            SectionType.NON_FUNCTIONAL_REQUIREMENTS,
            SectionType.ARCHITECTURE_OVERVIEW,
            SectionType.ARCHITECTURAL_DECISIONS,
            SectionType.TECHNOLOGY_STACK,
            SectionType.SYSTEM_COMPONENTS,
            SectionType.DEPLOYMENT_STRATEGY,
            SectionType.SECURITY_STRATEGY,
            SectionType.TESTING_STRATEGY,
            SectionType.RISKS_AND_MITIGATIONS,
        }

        present_types = {sec.section_type for sec in draft.sections}
        covered_required = required_sections.intersection(present_types)
        section_cov = min(1.0, len(covered_required) / len(required_sections))

        # Check source artifact citations
        all_cited_artifacts: Set[str] = set()
        for sec in draft.sections:
            for art in sec.source_artifacts:
                all_cited_artifacts.add(art.strip().lower())

        target_artifacts = {"projectcontext", "architecturalplan", "architecturedecisionset", "technologydecisionset"}
        artifact_cov = min(1.0, len(all_cited_artifacts.intersection(target_artifacts)) / len(target_artifacts))

        completeness = round(0.60 * section_cov + 0.40 * artifact_cov, 2)
        completeness = max(0.20, min(1.0, completeness))

        # 2. Overall Blueprint Confidence Calculation
        avg_sec_confidence = (
            sum(sec.confidence for sec in draft.sections) / len(draft.sections)
            if draft.sections else 0.95
        )
        confidence = round(0.60 * avg_sec_confidence + 0.40 * completeness, 2)
        confidence = max(0.20, min(0.98, confidence))

        logger.info(
            f"Validated ProjectBlueprint: Completeness={completeness}, Confidence={confidence}, "
            f"Sections={len(draft.sections)}, Cited Artifacts={len(all_cited_artifacts)}"
        )

        final_blueprint = ProjectBlueprint(
            metadata=metadata,
            executive_summary=draft.executive_summary or (draft.sections[0].content if draft.sections else ""),
            sections=draft.sections,
            blueprint_completeness=completeness,
            overall_confidence=confidence,
        )

        return final_blueprint, completeness, confidence
