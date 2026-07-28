"""ReflectionEngine evaluating all upstream engineering artifacts and producing a ReflectionReport."""

import json
import time
from typing import Optional
from loguru import logger

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import ProjectBlueprint
from app.reflection.models import (
    DraftReflectionReport,
    ReflectionReport,
    ReflectionFinding,
    ReflectionMetadata,
    ReflectionResult,
    ReflectionCategory,
    FindingSeverity,
)
from app.reflection.validator import ReflectionValidator
from app.reflection.prompts import SYSTEM_REFLECTION_PROMPT, build_reflection_prompt
from app.reflection.exceptions import ReflectionError, ReflectionValidationError


class ReflectionEngine:
    """Engine reviewing ProjectContext, ArchitecturalPlan, ArchitectureDecisionSet, TechnologyDecisionSet, and ProjectBlueprint."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        validator: Optional[ReflectionValidator] = None,
    ) -> None:
        """Initialize ReflectionEngine with ModelRouter and ReflectionValidator."""
        self.router = router or ModelRouter()
        self.validator = validator or ReflectionValidator()
        logger.debug("Initialized ReflectionEngine.")

    def reflect(
        self,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        decision_set: ArchitectureDecisionSet,
        tech_set: TechnologyDecisionSet,
        blueprint: ProjectBlueprint,
        force: bool = False,
    ) -> ReflectionResult:
        """Perform senior architect design review across all engineering artifacts.

        Args:
            context: Validated ProjectContext.
            plan: Validated ArchitecturalPlan.
            decision_set: Validated ArchitectureDecisionSet.
            tech_set: Validated TechnologyDecisionSet.
            blueprint: Validated ProjectBlueprint.
            force: If True, bypass strict validation checks.

        Returns:
            ReflectionResult: Reflection report and quality telemetry.

        Raises:
            ReflectionError: If LLM call or JSON parsing fails.
        """
        logger.info(f"Starting Reflection Engine design review for blueprint: '{blueprint.metadata.blueprint_id}'")
        start_time = time.perf_counter()

        # Serialize input artifacts
        ctx_json = context.model_dump_json(indent=2)
        plan_json = plan.model_dump_json(indent=2)
        dec_json = decision_set.model_dump_json(indent=2)
        tech_json = tech_set.model_dump_json(indent=2)
        bp_json = blueprint.model_dump_json(indent=2)

        prompt_obj = Prompt(
            user_prompt=build_reflection_prompt(
                context_json=ctx_json,
                plan_json=plan_json,
                decisions_json=dec_json,
                tech_json=tech_json,
                blueprint_json=bp_json,
            ),
            system_prompt=SYSTEM_REFLECTION_PROMPT,
            temperature=0.1,
        )

        # 1. Execute LLM call via ModelRouter (role=ModelRole.REFLECTION)
        try:
            llm_response = self.router.generate(role=ModelRole.REFLECTION, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during reflection review: {err}")
            raise ReflectionError(f"Reflection review failed: {err}") from err

        raw_output = llm_response.content.strip()

        # Clean markdown code blocks if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        # 2. Parse JSON into DraftReflectionReport
        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON output during reflection review: {err}. Snippet: {raw_output[:200]}")
            raise ReflectionError(f"Reflection LLM returned invalid JSON output: {err}") from err

        try:
            draft = self._parse_json_to_draft(raw_json)
        except Exception as err:
            logger.error(f"Failed to convert JSON to DraftReflectionReport: {err}")
            raise ReflectionError(f"LLM output violated DraftReflectionReport schema: {err}") from err

        # 3. Construct ReflectionMetadata
        metadata = ReflectionMetadata(
            blueprint_id=blueprint.metadata.blueprint_id,
            analysis_id=plan.metadata.analysis_id or context.title,
            plan_id=plan.metadata.plan_id,
            decision_set_id=decision_set.set_id,
            technology_set_id=tech_set.set_id,
            report_version="1.0.0",
            reviewer_version="1.0.0",
        )

        # 4. Validate and promote Draft -> ReflectionReport
        final_report, quality_score, completeness = self.validator.validate_and_promote(
            draft=draft,
            metadata=metadata,
            context=context,
            plan=plan,
            decision_set=decision_set,
            tech_set=tech_set,
            blueprint=blueprint,
        )

        duration = time.perf_counter() - start_time

        logger.info(
            f"Reflection Engine complete in {duration:.2f}s. "
            f"Findings: {len(final_report.findings)}, Quality Score: {quality_score}/10.0, "
            f"Completeness: {completeness}"
        )

        return ReflectionResult(
            metadata=metadata,
            report=final_report,
            overall_quality_score=quality_score,
            reflection_completeness=completeness,
            execution_duration_seconds=duration,
            model_used=llm_response.model,
            validation_passed=True,
        )

    def _parse_json_to_draft(self, data: dict) -> DraftReflectionReport:
        """Parse raw dictionary into typed DraftReflectionReport."""
        findings_list: list[ReflectionFinding] = []

        raw_findings = data.get("findings", [])
        if not isinstance(raw_findings, list):
            raw_findings = []

        for f in raw_findings:
            if not isinstance(f, dict):
                continue

            cat_str = f.get("category", "QUALITY").upper()
            try:
                cat_enum = ReflectionCategory(cat_str)
            except ValueError:
                cat_enum = ReflectionCategory.QUALITY

            sev_str = f.get("severity", "MEDIUM").upper()
            try:
                sev_enum = FindingSeverity(sev_str)
            except ValueError:
                sev_enum = FindingSeverity.MEDIUM

            finding_obj = ReflectionFinding(
                category=cat_enum,
                severity=sev_enum,
                title=f.get("title", "Design Review Observation"),
                description=f.get("description", ""),
                affected_artifacts=f.get("affected_artifacts", []),
                source_references=f.get("source_references", []),
                recommendation=f.get("recommendation", "Review artifact implementation."),
                expected_benefit=f.get("expected_benefit", "Improved architectural clarity."),
                confidence=float(f.get("confidence", 0.90)),
            )
            findings_list.append(finding_obj)

        return DraftReflectionReport(
            executive_summary=data.get("executive_summary", ""),
            overall_quality_score=float(data.get("overall_quality_score", 8.5)),
            strengths=data.get("strengths", []),
            weaknesses=data.get("weaknesses", []),
            findings=findings_list,
            recommendations=data.get("recommendations", []),
            risks=data.get("risks", []),
            improvement_opportunities=data.get("improvement_opportunities", []),
        )
