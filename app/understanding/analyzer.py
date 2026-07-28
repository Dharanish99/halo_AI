"""ProjectAnalyzer orchestrating project idea discovery and understanding."""

import json
import time
from typing import Optional
from loguru import logger
from pydantic import ValidationError

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.understanding.models import (
    ProjectContext,
    AnalysisMetadata,
    AnalysisResult,
    Requirement,
    Constraint,
    Assumption,
    Unknown,
    RequirementType,
)
from app.understanding.clarification import ClarificationEngine
from app.understanding.prompts import SYSTEM_ANALYSIS_PROMPT, build_analysis_prompt
from app.understanding.exceptions import (
    InvalidProjectDescriptionError,
    StructuredOutputError,
)


class ProjectAnalyzer:
    """Analyzer executing LLM project understanding, JSON parsing, and readiness evaluation."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        clarification_engine: Optional[ClarificationEngine] = None,
    ) -> None:
        """Initialize ProjectAnalyzer with ModelRouter and ClarificationEngine."""
        self.router = router or ModelRouter()
        self.clarification_engine = clarification_engine or ClarificationEngine()
        logger.debug("Initialized ProjectAnalyzer.")

    def analyze(self, user_idea: str) -> AnalysisResult:
        """Analyze a software idea and return structured AnalysisResult.

        Args:
            user_idea: Raw software idea string.

        Returns:
            AnalysisResult: Fully structured context, questions, readiness state, and metadata.

        Raises:
            InvalidProjectDescriptionError: If user_idea is empty or whitespace.
            StructuredOutputError: If LLM output fails JSON parsing or schema validation.
        """
        if not user_idea or not user_idea.strip():
            raise InvalidProjectDescriptionError("Project idea prompt cannot be empty.")

        idea_clean = user_idea.strip()
        logger.info(f"Starting Project Understanding analysis for idea: '{idea_clean[:60]}...'")

        start_time = time.perf_counter()

        # Build prompt with temperature=0.1
        prompt_obj = Prompt(
            user_prompt=build_analysis_prompt(idea_clean),
            system_prompt=SYSTEM_ANALYSIS_PROMPT,
            temperature=0.1,
        )

        # Execute generation via Intelligence ModelRouter
        try:
            llm_response = self.router.generate(role=ModelRole.ANALYZER, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during project analysis: {err}")
            raise

        raw_output = llm_response.content.strip()

        # Clean stray markdown fencing if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        # Parse JSON
        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON output: {err}. Raw text: {raw_output[:200]}")
            raise StructuredOutputError(f"LLM returned invalid JSON output: {err}") from err

        # Construct ProjectContext
        try:
            context = self._parse_json_to_context(raw_json)
        except Exception as err:
            logger.error(f"Failed to convert JSON to ProjectContext: {err}")
            raise StructuredOutputError(f"LLM output violated ProjectContext schema: {err}") from err

        # Evaluate confidence, clarification questions, and readiness deterministically
        questions, readiness, confidence = self.clarification_engine.generate_questions_and_eval_readiness(
            context=context,
            raw_prompt_length=len(idea_clean),
        )

        duration = time.perf_counter() - start_time
        metadata = AnalysisMetadata()

        logger.info(
            f"Project Analysis complete in {duration:.2f}s. "
            f"Readiness: {readiness.value}, Confidence: {confidence}, Questions: {len(questions)}"
        )

        return AnalysisResult(
            metadata=metadata,
            context=context,
            readiness=readiness,
            clarification_questions=questions,
            analysis_duration_seconds=duration,
            model_used=llm_response.model,
        )

    def _parse_json_to_context(self, data: dict) -> ProjectContext:
        """Parse dictionary into typed ProjectContext with safe list handling."""
        func_reqs = [
            Requirement(
                title=req.get("title", "Requirement"),
                description=req.get("description", ""),
                type=RequirementType.FUNCTIONAL,
                category=req.get("category"),
            )
            for req in data.get("functional_requirements", [])
            if isinstance(req, dict)
        ]

        non_func_reqs = [
            Requirement(
                title=req.get("title", "Requirement"),
                description=req.get("description", ""),
                type=RequirementType.NON_FUNCTIONAL,
                category=req.get("category"),
            )
            for req in data.get("non_functional_requirements", [])
            if isinstance(req, dict)
        ]

        constraints = [
            Constraint(
                title=c.get("title", "Constraint"),
                description=c.get("description", ""),
                category=c.get("category", "general"),
            )
            for c in data.get("constraints", [])
            if isinstance(c, dict)
        ]

        assumptions = [
            Assumption(
                statement=a.get("statement", ""),
                rationale=a.get("rationale", ""),
            )
            for a in data.get("assumptions", [])
            if isinstance(a, dict)
        ]

        unknowns = [
            Unknown(
                topic=u.get("topic", ""),
                impact=u.get("impact", "HIGH"),
            )
            for u in data.get("unknowns", [])
            if isinstance(u, dict)
        ]

        return ProjectContext(
            title=data.get("title", "Untitled Project"),
            summary=data.get("summary", ""),
            project_type=data.get("project_type", "Web Application"),
            primary_domain=data.get("primary_domain", "Software System"),
            secondary_domains=data.get("secondary_domains", []),
            tags=data.get("tags", []),
            target_users=data.get("target_users", []),
            platforms=data.get("platforms", []),
            functional_requirements=func_reqs,
            non_functional_requirements=non_func_reqs,
            constraints=constraints,
            assumptions=assumptions,
            unknowns=unknowns,
        )
