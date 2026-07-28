"""TechnologySelectionEngine evaluating ArchitectureDecisionSet and recommending concrete technologies."""

import json
import time
from typing import Optional
from loguru import logger

from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import (
    DraftTechnologyDecisionSet,
    TechnologyDecisionSet,
    TechnologyDecisionRecord,
    TechnologyRecommendation,
    TechnologyProfile,
    SelectionEvidence,
    TechAlternative,
    OperationalAssessment,
    CompatibilityEdge,
    TDRMetadata,
    TechnologyResult,
    TechCategory,
    TechPriority,
    ComplexityLevel,
    MaturityLevel,
)
from app.technology.validator import TechnologyStackValidator
from app.technology.prompts import SYSTEM_TECHNOLOGY_PROMPT, build_technology_prompt
from app.technology.exceptions import TechnologySelectionError, TechnologyCoverageError


class TechnologySelectionEngine:
    """Engine analyzing ArchitectureDecisionSet and recommending concrete, battle-tested technologies."""

    def __init__(
        self,
        router: Optional[ModelRouter] = None,
        validator: Optional[TechnologyStackValidator] = None,
    ) -> None:
        """Initialize TechnologySelectionEngine with ModelRouter and TechnologyStackValidator."""
        self.router = router or ModelRouter()
        self.validator = validator or TechnologyStackValidator()
        logger.debug("Initialized TechnologySelectionEngine.")

    def select_technologies(
        self,
        decision_set: ArchitectureDecisionSet,
        force: bool = False,
    ) -> TechnologyResult:
        """Evaluate an ArchitectureDecisionSet and produce a validated TechnologyDecisionSet.

        Args:
            decision_set: Validated ArchitectureDecisionSet from Milestone 05.
            force: If True, bypass strict validation checks.

        Returns:
            TechnologyResult: Technology decision set and execution metrics.

        Raises:
            TechnologySelectionError: If LLM fails or JSON parsing violates schema.
        """
        logger.info(f"Starting Technology Selection Engine for decision_set_id: '{decision_set.set_id}'")
        start_time = time.perf_counter()

        prompt_obj = Prompt(
            user_prompt=build_technology_prompt(decision_set.model_dump()),
            system_prompt=SYSTEM_TECHNOLOGY_PROMPT,
            temperature=0.2,
        )

        # 1. Execute LLM call via ModelRouter (role=ModelRole.TECHNOLOGY)
        try:
            llm_response = self.router.generate(role=ModelRole.TECHNOLOGY, prompt=prompt_obj)
        except IntelligenceError as err:
            logger.error(f"Intelligence router failure during technology selection: {err}")
            raise TechnologySelectionError(f"Technology selection failed: {err}") from err

        raw_output = llm_response.content.strip()

        # Clean markdown code blocks if present
        if raw_output.startswith("```"):
            lines = raw_output.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_output = "\n".join(lines).strip()

        # 2. Parse JSON into DraftTechnologyDecisionSet
        try:
            raw_json = json.loads(raw_output)
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON output during technology selection: {err}. Snippet: {raw_output[:200]}")
            raise TechnologySelectionError(f"Technology Selection LLM returned invalid JSON output: {err}") from err

        try:
            draft = self._parse_json_to_draft(raw_json)
        except Exception as err:
            logger.error(f"Failed to convert JSON to DraftTechnologyDecisionSet: {err}")
            raise TechnologySelectionError(f"LLM output violated DraftTechnologyDecisionSet schema: {err}") from err

        # 3. Construct TDRMetadata
        metadata = TDRMetadata(
            decision_set_id=decision_set.set_id,
            plan_id=decision_set.plan_id,
            analysis_id=decision_set.analysis_id,
            tech_version="1.0.0",
        )

        # 4. Validate and promote Draft -> TechnologyDecisionSet
        final_set, completeness, confidence = self.validator.validate_and_promote(
            draft=draft,
            decision_set=decision_set,
            metadata=metadata,
        )

        duration = time.perf_counter() - start_time

        logger.info(
            f"Technology Selection complete in {duration:.2f}s. "
            f"Recommendations: {len(final_set.recommendations)}, Completeness: {completeness}, "
            f"Confidence: {confidence}, Compatibility Edges: {len(final_set.compatibility_matrix)}"
        )

        return TechnologyResult(
            metadata=metadata,
            tech_set=final_set,
            technology_completeness=completeness,
            stack_confidence=confidence,
            execution_duration_seconds=duration,
            model_used=llm_response.model,
            validation_passed=True,
        )

    def _parse_json_to_draft(self, data: dict) -> DraftTechnologyDecisionSet:
        """Parse raw dictionary into typed DraftTechnologyDecisionSet."""
        recommendations_list: list[TechnologyDecisionRecord] = []

        raw_recs = data.get("recommendations", [])
        if not isinstance(raw_recs, list):
            raw_recs = []

        for idx, r in enumerate(raw_recs, 1):
            if not isinstance(r, dict):
                continue

            category_str = r.get("category", "BACKEND").upper()
            try:
                category_enum = TechCategory(category_str)
            except ValueError:
                category_enum = TechCategory.BACKEND

            priority_str = r.get("priority", "HIGH").upper()
            try:
                priority_enum = TechPriority(priority_str)
            except ValueError:
                priority_enum = TechPriority.HIGH

            # Parse Recommendation & Profile
            raw_rec = r.get("recommendation", {})
            if isinstance(raw_rec, dict):
                rec_name = raw_rec.get("recommended_name", "Python/FastAPI")
                ver_strat = raw_rec.get("version_strategy", "Current LTS")
                rationale_str = raw_rec.get("rationale", "")

                raw_prof = raw_rec.get("profile", {})
                if isinstance(raw_prof, dict):
                    mat_str = raw_prof.get("maturity", "MATURE").upper()
                    try:
                        mat_enum = MaturityLevel(mat_str)
                    except ValueError:
                        mat_enum = MaturityLevel.MATURE

                    profile_obj = TechnologyProfile(
                        name=raw_prof.get("name", rec_name),
                        licensing=raw_prof.get("licensing", "Open Source"),
                        maturity=mat_enum,
                        lifecycle=raw_prof.get("lifecycle", ver_strat),
                        community_support=raw_prof.get("community_support", "Global Ecosystem"),
                        official_docs_url=raw_prof.get("official_docs_url", ""),
                        known_limitations=raw_prof.get("known_limitations", []),
                    )
                else:
                    profile_obj = TechnologyProfile(name=rec_name)

                rec_wrapper = TechnologyRecommendation(
                    profile=profile_obj,
                    recommended_name=rec_name,
                    version_strategy=ver_strat,
                    rationale=rationale_str,
                )
            else:
                profile_obj = TechnologyProfile(name="Technology")
                rec_wrapper = TechnologyRecommendation(
                    profile=profile_obj,
                    recommended_name="Technology",
                    version_strategy="Current LTS",
                    rationale="",
                )

            # Parse Selection Evidence
            raw_ev = r.get("selection_evidence", {})
            if isinstance(raw_ev, dict):
                evidence_obj = SelectionEvidence(
                    requirement_refs=raw_ev.get("requirement_refs", []),
                    adr_refs=raw_ev.get("adr_refs", []),
                    constraints_satisfied=raw_ev.get("constraints_satisfied", []),
                    quality_attributes_supported=raw_ev.get("quality_attributes_supported", []),
                )
            else:
                evidence_obj = SelectionEvidence()

            # Parse Alternatives
            alts: list[TechAlternative] = []
            for alt in r.get("alternatives_considered", []):
                if isinstance(alt, dict):
                    alts.append(
                        TechAlternative(
                            name=alt.get("name", "Alternative Tech"),
                            version_range=alt.get("version_range", "Latest"),
                            suitability_score=float(alt.get("suitability_score", 0.6)),
                            advantages=alt.get("advantages", []),
                            disadvantages=alt.get("disadvantages", []),
                            reason_for_rejection=alt.get("reason_for_rejection"),
                        )
                    )

            # Parse Operational Assessment
            raw_op = r.get("operational_assessment", {})
            if isinstance(raw_op, dict):
                op_obj = OperationalAssessment(
                    deployment_complexity=ComplexityLevel(raw_op.get("deployment_complexity", "MODERATE").upper()) if raw_op.get("deployment_complexity") in ("LOW", "MODERATE", "HIGH", "VERY_HIGH") else ComplexityLevel.MODERATE,
                    maintenance_burden=ComplexityLevel(raw_op.get("maintenance_burden", "MODERATE").upper()) if raw_op.get("maintenance_burden") in ("LOW", "MODERATE", "HIGH", "VERY_HIGH") else ComplexityLevel.MODERATE,
                    scalability_rating=raw_op.get("scalability_rating", "High Horizontal Elasticity"),
                    observability_support=raw_op.get("observability_support", "OpenTelemetry Support"),
                    security_posture=raw_op.get("security_posture", "Enterprise Grade Security"),
                    performance_rating=raw_op.get("performance_rating", "Sub-millisecond Latency"),
                    cost_impact=raw_op.get("cost_impact", "Low Infrastructure Cost"),
                    developer_experience=raw_op.get("developer_experience", "High Type Safety & Tooling"),
                )
            else:
                op_obj = OperationalAssessment()

            learning_str = r.get("learning_curve", "MODERATE").upper()
            try:
                learning_enum = ComplexityLevel(learning_str)
            except ValueError:
                learning_enum = ComplexityLevel.MODERATE

            tdr_obj = TechnologyDecisionRecord(
                tdr_number=int(r.get("tdr_number", idx)),
                category=category_enum,
                priority=priority_enum,
                recommendation=rec_wrapper,
                selection_evidence=evidence_obj,
                alternatives_considered=alts,
                operational_assessment=op_obj,
                learning_curve=learning_enum,
                risks=r.get("risks", []),
                mitigation=r.get("mitigation", ""),
                confidence=float(r.get("confidence", 0.88)),
            )
            recommendations_list.append(tdr_obj)

        # Parse Compatibility Edges
        edges: list[CompatibilityEdge] = []
        for edge in data.get("compatibility_edges", []):
            if isinstance(edge, dict):
                edges.append(
                    CompatibilityEdge(
                        source_tech=edge.get("source_tech", "Source"),
                        target_tech=edge.get("target_tech", "Target"),
                        compatibility_status=edge.get("compatibility_status", "COMPATIBLE"),
                        notes=edge.get("notes", ""),
                    )
                )

        return DraftTechnologyDecisionSet(
            recommendations=recommendations_list,
            stack_rationale=data.get("stack_rationale", ""),
            compatibility_edges=edges,
        )
