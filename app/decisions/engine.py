"""ArchitectureDecisionEngine evaluating ArchitecturalPlan and generating Architecture Decision Records (ADRs)."""

import json
import time
from typing import Optional
from loguru import logger

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.planning.models import ArchitecturalPlan
from app.decisions.models import (
    DraftArchitectureDecisionSet,
    ArchitectureDecisionSet,
    ArchitectureDecisionRecord,
    Alternative,
    TradeOffImpact,
    ADRRelationship,
    ADRMetadata,
    DecisionResult,
    DecisionCategory,
    DecisionPriority,
    ADRStatus,
    RelationshipType,
)
from app.decisions.validator import ADRValidator
from app.decisions.prompts import SYSTEM_DECISION_PROMPT, build_decision_prompt
from app.decisions.exceptions import ADRValidationError, DecisionError


class ArchitectureDecisionEngine:
    """Engine evaluating ArchitecturalPlan and generating Architecture Decision Records (ADRs)."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        validator: Optional[ADRValidator] = None,
    ) -> None:
        """Initialize ArchitectureDecisionEngine with ModelRouter and ADRValidator."""
        self.router = router or ModelRouter()
        self.validator = validator or ADRValidator()
        logger.debug("Initialized ArchitectureDecisionEngine.")

    def decide(
        self,
        plan: ArchitecturalPlan,
        force: bool = False,
    ) -> DecisionResult:
        """Evaluate an ArchitecturalPlan and generate a validated ArchitectureDecisionSet.

        Args:
            plan: Validated ArchitecturalPlan from Milestone 04.
            force: If True, bypass strict validation checks.

        Returns:
            DecisionResult: Decision set and execution metrics.

        Raises:
            ADRValidationError: If plan or LLM output fails schema validation.
            DecisionError: On intelligence layer failures.
        """
        logger.info(f"Starting Architecture Decision Engine for plan_id: '{plan.metadata.plan_id}'")
        start_time = time.perf_counter()

        prompt_obj = Prompt(
            user_prompt=build_decision_prompt(plan.model_dump()),
            system_prompt=SYSTEM_DECISION_PROMPT,
            temperature=0.2,
        )

        # 1. Execute LLM call via ModelRouter (role=ModelRole.DECISION)
        try:
            llm_response = self.router.generate(role=ModelRole.DECISION, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during architecture decision generation: {err}")
            raise DecisionError(f"Decision generation failed: {err}") from err

        raw_output = llm_response.content.strip()

        # Clean markdown code blocks if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        # 2. Parse JSON into DraftArchitectureDecisionSet
        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON output during decision generation: {err}. Snippet: {raw_output[:200]}")
            raise ADRValidationError(f"Decision Engine LLM returned invalid JSON output: {err}") from err

        try:
            draft = self._parse_json_to_draft(raw_json)
        except Exception as err:
            logger.error(f"Failed to convert JSON to DraftArchitectureDecisionSet: {err}")
            raise ADRValidationError(f"LLM output violated DraftArchitectureDecisionSet schema: {err}") from err

        # 3. Construct ADRMetadata
        metadata = ADRMetadata(
            analysis_id=plan.metadata.analysis_id,
            plan_id=plan.metadata.plan_id,
            decision_version="1.0.0",
            planner_version=plan.metadata.planner_version,
        )

        # 4. Validate and promote Draft -> ArchitectureDecisionSet
        final_set, completeness, confidence = self.validator.validate_and_promote(
            draft=draft,
            plan=plan,
            metadata=metadata,
        )

        duration = time.perf_counter() - start_time

        logger.info(
            f"Architecture Decisions complete in {duration:.2f}s. "
            f"ADRs: {len(final_set.decisions)}, Completeness: {completeness}, Confidence: {confidence}, "
            f"Graph Links: {len(final_set.decision_graph)}"
        )

        return DecisionResult(
            metadata=metadata,
            decision_set=final_set,
            decision_completeness=completeness,
            decision_confidence=confidence,
            decision_duration_seconds=duration,
            model_used=llm_response.model,
            validation_passed=True,
        )

    def _parse_json_to_draft(self, data: dict) -> DraftArchitectureDecisionSet:
        """Parse raw dictionary into typed DraftArchitectureDecisionSet."""
        decisions_list: list[ArchitectureDecisionRecord] = []

        raw_decisions = data.get("decisions", [])
        if not isinstance(raw_decisions, list):
            raw_decisions = []

        for idx, d in enumerate(raw_decisions, 1):
            if not isinstance(d, dict):
                continue

            category_str = d.get("category", "STRUCTURE").upper()
            try:
                category_enum = DecisionCategory(category_str)
            except ValueError:
                category_enum = DecisionCategory.STRUCTURE

            priority_str = d.get("priority", "HIGH").upper()
            try:
                priority_enum = DecisionPriority(priority_str)
            except ValueError:
                priority_enum = DecisionPriority.HIGH

            status_str = d.get("status", "ACCEPTED").upper()
            try:
                status_enum = ADRStatus(status_str)
            except ValueError:
                status_enum = ADRStatus.ACCEPTED

            # Parse Alternatives
            alts: list[Alternative] = []
            for alt in d.get("alternatives_considered", []):
                if isinstance(alt, dict):
                    alts.append(
                        Alternative(
                            title=alt.get("title", "Option"),
                            description=alt.get("description", ""),
                            pros=alt.get("pros", []),
                            cons=alt.get("cons", []),
                            suitability_score=float(alt.get("suitability_score", 0.7)),
                            reason_for_rejection=alt.get("reason_for_rejection"),
                        )
                    )

            # Parse TradeOffImpact
            raw_tradeoff = d.get("tradeoffs", {})
            if isinstance(raw_tradeoff, dict):
                tradeoff = TradeOffImpact(
                    benefits=raw_tradeoff.get("benefits", []),
                    costs=raw_tradeoff.get("costs", []),
                    complexity_impact=raw_tradeoff.get("complexity_impact", "Moderate"),
                    maintainability_impact=raw_tradeoff.get("maintainability_impact", "Positive"),
                    scalability_impact=raw_tradeoff.get("scalability_impact", "Positive"),
                    operational_impact=raw_tradeoff.get("operational_impact", "Moderate"),
                )
            else:
                tradeoff = TradeOffImpact()

            # Parse Relationships
            rels: list[ADRRelationship] = []
            for rel in d.get("relationships", []):
                if isinstance(rel, dict):
                    rel_type_str = rel.get("relationship_type", "DEPENDS_ON").upper()
                    try:
                        rel_type_enum = RelationshipType(rel_type_str)
                    except ValueError:
                        rel_type_enum = RelationshipType.DEPENDS_ON

                    rels.append(
                        ADRRelationship(
                            target_adr_id=str(rel.get("target_adr_id", "")),
                            relationship_type=rel_type_enum,
                            description=rel.get("description", ""),
                        )
                    )

            adr_obj = ArchitectureDecisionRecord(
                adr_number=int(d.get("adr_number", idx)),
                title=d.get("title", f"ADR-{idx}"),
                category=category_enum,
                priority=priority_enum,
                decision_intent=d.get("decision_intent", "Scalability & Resilience"),
                constraints_satisfied=d.get("constraints_satisfied", []),
                status=status_enum,
                context=d.get("context", ""),
                decision=d.get("decision", ""),
                rationale=d.get("rationale", ""),
                selected_alternative=d.get("selected_alternative", d.get("title", "")),
                alternatives_considered=alts,
                tradeoffs=tradeoff,
                requirement_refs=d.get("requirement_refs", []),
                related_subsystems=d.get("related_subsystems", []),
                risks_addressed=d.get("risks_addressed", []),
                relationships=rels,
                confidence=float(d.get("confidence", 0.85)),
            )
            decisions_list.append(adr_obj)

        return DraftArchitectureDecisionSet(
            decisions=decisions_list,
            overall_reasoning=data.get("overall_reasoning", ""),
        )
