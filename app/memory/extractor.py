"""KnowledgeExtractor extracting reusable architectural patterns and lessons learned from validated artifacts."""

import json
from typing import Optional, List, Dict, Any, Tuple
from loguru import logger

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import ProjectBlueprint
from app.reflection.models import ReflectionReport
from app.memory.models import EngineeringPattern
from app.memory.prompts import SYSTEM_MEMORY_PROMPT, build_memory_prompt
from app.memory.exceptions import KnowledgeExtractionError


class KnowledgeExtractor:
    """Extractor discovering reusable architectural patterns and lessons learned using LLM synthesis."""

    def __init__(self, router: Optional[ModelRouter] = None) -> None:
        """Initialize KnowledgeExtractor with ModelRouter."""
        self.router = router or ModelRouter()
        logger.debug("Initialized KnowledgeExtractor.")

    def extract_knowledge(
        self,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        decision_set: ArchitectureDecisionSet,
        tech_set: TechnologyDecisionSet,
        blueprint: ProjectBlueprint,
        reflection_report: ReflectionReport,
    ) -> Tuple[List[EngineeringPattern], List[Dict[str, Any]]]:
        """Extract reusable engineering patterns and lessons learned from all 6 validated artifacts.

        Returns:
            Tuple[List[EngineeringPattern], List[Dict[str, Any]]]: Extracted patterns and lessons learned list.

        Raises:
            KnowledgeExtractionError: If LLM call or parsing fails.
        """
        logger.info(f"Extracting reusable knowledge for project: '{context.title}'")

        # Serialize artifacts
        ctx_json = context.model_dump_json(indent=2)
        plan_json = plan.model_dump_json(indent=2)
        dec_json = decision_set.model_dump_json(indent=2)
        tech_json = tech_set.model_dump_json(indent=2)
        bp_json = blueprint.model_dump_json(indent=2)
        ref_json = reflection_report.model_dump_json(indent=2)

        prompt_obj = Prompt(
            user_prompt=build_memory_prompt(
                context_json=ctx_json,
                plan_json=plan_json,
                decisions_json=dec_json,
                tech_json=tech_json,
                blueprint_json=bp_json,
                reflection_json=ref_json,
            ),
            system_prompt=SYSTEM_MEMORY_PROMPT,
            temperature=0.0,
        )

        try:
            llm_response = self.router.generate(role=ModelRole.MEMORY, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during knowledge extraction: {err}")
            raise KnowledgeExtractionError(f"Knowledge extraction failed: {err}") from err

        raw_output = llm_response.content.strip()

        # Clean markdown code blocks if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.warning(f"Knowledge extraction returned non-JSON output. Generating fallback patterns: {err}")
            return self._fallback_extraction(context, plan, tech_set)

        patterns: List[EngineeringPattern] = []
        prov = {"title": context.title, "analysis_id": plan.metadata.analysis_id or context.title}

        for p in raw_json.get("patterns", []):
            if isinstance(p, dict):
                patterns.append(
                    EngineeringPattern(
                        title=p.get("title", f"Pattern for {context.title}"),
                        category=p.get("category", "Architecture"),
                        problem_statement=p.get("problem_statement", context.summary),
                        solution_approach=p.get("solution_approach", plan.style_reasoning),
                        reusable_subsystems=p.get("reusable_subsystems", [s.name for s in plan.major_subsystems]),
                        recommended_tech_stack=p.get("recommended_tech_stack", [rec.recommendation.recommended_name for rec in tech_set.recommendations]),
                        provenance=prov,
                    )
                )

        lessons = raw_json.get("lessons_learned", [])
        if not isinstance(lessons, list):
            lessons = []

        if not patterns:
            return self._fallback_extraction(context, plan, tech_set)

        logger.info(f"Extracted {len(patterns)} patterns and {len(lessons)} lessons learned.")
        return patterns, lessons

    def _fallback_extraction(
        self,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        tech_set: TechnologyDecisionSet,
    ) -> Tuple[List[EngineeringPattern], List[Dict[str, Any]]]:
        """Fallback pattern extraction when LLM JSON parsing fails."""
        prov = {"title": context.title, "analysis_id": plan.metadata.analysis_id or context.title}
        pattern = EngineeringPattern(
            title=f"{plan.architecture_style.value} Pattern - {context.title}",
            category="Architecture",
            problem_statement=context.summary or "System architecture requirement",
            solution_approach=plan.style_reasoning or "Modular architecture separation",
            reusable_subsystems=[s.name for s in plan.major_subsystems],
            recommended_tech_stack=[rec.recommendation.recommended_name for rec in tech_set.recommendations],
            provenance=prov,
        )
        return [pattern], []
