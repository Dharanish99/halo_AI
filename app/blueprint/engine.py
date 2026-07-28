"""BlueprintGenerationEngine synthesizing all engineering artifacts into a ProjectBlueprint."""

import json
import time
from pathlib import Path
from typing import Optional
from loguru import logger

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import (
    DraftProjectBlueprint,
    ProjectBlueprint,
    BlueprintSection,
    BlueprintMetadata,
    BlueprintResult,
    SectionType,
)
from app.blueprint.validator import BlueprintValidator
from app.blueprint.exporter import BlueprintExporter
from app.blueprint.prompts import SYSTEM_BLUEPRINT_PROMPT, build_blueprint_prompt
from app.blueprint.exceptions import BlueprintGenerationError, BlueprintValidationError


class BlueprintGenerationEngine:
    """Engine synthesizing ProjectContext, ArchitecturalPlan, ArchitectureDecisionSet, and TechnologyDecisionSet into a ProjectBlueprint."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        validator: Optional[BlueprintValidator] = None,
        exporter: Optional[BlueprintExporter] = None,
    ) -> None:
        """Initialize BlueprintGenerationEngine with ModelRouter, BlueprintValidator, and BlueprintExporter."""
        self.router = router or ModelRouter()
        self.validator = validator or BlueprintValidator()
        self.exporter = exporter or BlueprintExporter()
        logger.debug("Initialized BlueprintGenerationEngine.")

    def generate_blueprint(
        self,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        decision_set: ArchitectureDecisionSet,
        tech_set: TechnologyDecisionSet,
        force: bool = False,
        output_dir: Optional[Path | str] = None,
    ) -> BlueprintResult:
        """Synthesize all 4 validated artifacts into a ProjectBlueprint and export to Markdown and JSON.

        Args:
            context: Validated ProjectContext.
            plan: Validated ArchitecturalPlan.
            decision_set: Validated ArchitectureDecisionSet.
            tech_set: Validated TechnologyDecisionSet.
            force: If True, bypass strict validation checks.
            output_dir: Target directory for exports.

        Returns:
            BlueprintResult: Generated blueprint, file export paths, and execution metrics.

        Raises:
            BlueprintGenerationError: If LLM call or JSON parsing violates schema.
        """
        logger.info(f"Starting Blueprint Generation Engine for project: '{context.title}'")
        start_time = time.perf_counter()

        # Serialize input artifacts
        ctx_json = context.model_dump_json(indent=2)
        plan_json = plan.model_dump_json(indent=2)
        dec_json = decision_set.model_dump_json(indent=2)
        tech_json = tech_set.model_dump_json(indent=2)

        prompt_obj = Prompt(
            user_prompt=build_blueprint_prompt(
                context_json=ctx_json,
                plan_json=plan_json,
                decisions_json=dec_json,
                tech_json=tech_json,
            ),
            system_prompt=SYSTEM_BLUEPRINT_PROMPT,
            temperature=0.1,
        )

        # 1. Execute LLM call via ModelRouter (role=ModelRole.BLUEPRINT)
        try:
            llm_response = self.router.generate(role=ModelRole.BLUEPRINT, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during blueprint generation: {err}")
            raise BlueprintGenerationError(f"Blueprint generation failed: {err}") from err

        raw_output = llm_response.content.strip()

        # Clean markdown code blocks if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        # 2. Parse JSON into DraftProjectBlueprint
        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON output during blueprint generation: {err}. Snippet: {raw_output[:200]}")
            raise BlueprintGenerationError(f"Blueprint Generation LLM returned invalid JSON output: {err}") from err

        try:
            draft = self._parse_json_to_draft(raw_json)
        except Exception as err:
            logger.error(f"Failed to convert JSON to DraftProjectBlueprint: {err}")
            raise BlueprintGenerationError(f"LLM output violated DraftProjectBlueprint schema: {err}") from err

        # 3. Construct BlueprintMetadata
        metadata = BlueprintMetadata(
            analysis_id=plan.metadata.analysis_id or context.title,
            plan_id=plan.metadata.plan_id,
            decision_set_id=decision_set.set_id,
            technology_set_id=tech_set.set_id,
            blueprint_version="1.0.0",
            generator_version="1.0.0",
        )

        # 4. Validate and promote Draft -> ProjectBlueprint
        final_blueprint, completeness, confidence = self.validator.validate_and_promote(
            draft=draft,
            metadata=metadata,
            context=context,
            plan=plan,
            decision_set=decision_set,
            tech_set=tech_set,
        )

        # 5. Export to Markdown and JSON files
        md_path, json_path = self.exporter.export(final_blueprint, output_dir=output_dir)

        duration = time.perf_counter() - start_time

        logger.info(
            f"Blueprint Generation complete in {duration:.2f}s. "
            f"Sections: {len(final_blueprint.sections)}, Completeness: {completeness}, "
            f"Confidence: {confidence}, Markdown Export: '{md_path}', JSON Export: '{json_path}'"
        )

        return BlueprintResult(
            metadata=metadata,
            blueprint=final_blueprint,
            blueprint_completeness=completeness,
            blueprint_confidence=confidence,
            markdown_export_path=md_path,
            json_export_path=json_path,
            execution_duration_seconds=duration,
            model_used=llm_response.model,
            validation_passed=True,
        )

    def _parse_json_to_draft(self, data: dict) -> DraftProjectBlueprint:
        """Parse raw dictionary into typed DraftProjectBlueprint."""
        sections_list: list[BlueprintSection] = []

        raw_sections = data.get("sections", [])
        if not isinstance(raw_sections, list):
            raw_sections = []

        for idx, s in enumerate(raw_sections, 1):
            if not isinstance(s, dict):
                continue

            sec_type_str = s.get("section_type", "EXECUTIVE_SUMMARY").upper()
            try:
                sec_type_enum = SectionType(sec_type_str)
            except ValueError:
                sec_type_enum = SectionType.EXECUTIVE_SUMMARY

            section_obj = BlueprintSection(
                section_type=sec_type_enum,
                title=s.get("title", f"Section {idx}"),
                content=s.get("content", ""),
                source_artifacts=s.get("source_artifacts", []),
                traceability=s.get("traceability", []),
                confidence=float(s.get("confidence", 0.95)),
            )
            sections_list.append(section_obj)

        return DraftProjectBlueprint(
            executive_summary=data.get("executive_summary", ""),
            sections=sections_list,
        )
