"""Clarification Engine evaluating project completeness, confidence, and readiness."""

from typing import List, Tuple
from loguru import logger

from app.understanding.models import (
    ProjectContext,
    ClarificationQuestion,
    QuestionPriority,
    ReadinessStatus,
)


class ClarificationEngine:
    """Engine calculating deterministic confidence score, clarification questions, and readiness state."""

    def calculate_confidence(self, context: ProjectContext, raw_prompt_length: int = 50) -> float:
        """Calculate overall project confidence deterministically (0.0 - 1.0).

        Algorithm evaluates:
        - Presence of core metadata (title, summary, target_users, platforms).
        - Volume of extracted functional requirements.
        - Penalties for High/Medium impact unknowns.
        - Penalties for unverified assumptions.
        - Extremely short raw input penalty.
        """
        score = 0.85  # Base initial confidence for discovery

        # Vague input penalty
        if raw_prompt_length < 20:
            score -= 0.40
        elif raw_prompt_length < 40:
            score -= 0.20

        # Completeness bonuses
        if len(context.target_users) > 0:
            score += 0.05
        else:
            score -= 0.10

        if len(context.platforms) > 0:
            score += 0.05
        else:
            score -= 0.10

        req_count = len(context.functional_requirements)
        if req_count >= 3:
            score += 0.05
        elif req_count == 0:
            score -= 0.20

        # Penalize for unknowns based on impact
        for unk in context.unknowns:
            impact_upper = str(unk.impact).upper()
            if impact_upper == "HIGH":
                score -= 0.15
            elif impact_upper == "MEDIUM":
                score -= 0.08
            else:
                score -= 0.03

        # Penalize for unverified assumptions
        score -= min(0.15, len(context.assumptions) * 0.04)

        # Clamp between 0.05 and 0.98
        confidence = round(max(0.05, min(0.98, score)), 2)
        logger.debug(f"Calculated deterministic confidence score: {confidence}")
        return confidence

    def generate_questions_and_eval_readiness(
        self,
        context: ProjectContext,
        raw_prompt_length: int = 50,
    ) -> Tuple[List[ClarificationQuestion], ReadinessStatus, float]:
        """Generate prioritized clarification questions and decide readiness status.

        Returns:
            Tuple[List[ClarificationQuestion], ReadinessStatus, float]:
                - Generated questions (max 10, ranked by priority)
                - Readiness decision
                - Calculated deterministic confidence score
        """
        confidence = self.calculate_confidence(context, raw_prompt_length)
        context.overall_confidence = confidence

        questions: List[ClarificationQuestion] = []
        q_id = 1

        # 1. Generate questions from Unknowns
        for unk in context.unknowns:
            impact_str = str(unk.impact).upper()
            priority = (
                QuestionPriority.HIGH if impact_str == "HIGH"
                else (QuestionPriority.MEDIUM if impact_str == "MEDIUM" else QuestionPriority.LOW)
            )
            questions.append(
                ClarificationQuestion(
                    id=q_id,
                    question=f"Could you specify the details regarding {unk.topic}?",
                    rationale=f"Unspecified topic impacting architecture choices.",
                    priority=priority,
                )
            )
            q_id += 1

        # 2. Generate questions for missing core attributes
        if not context.target_users and q_id <= 10:
            questions.append(
                ClarificationQuestion(
                    id=q_id,
                    question="Who are the primary target users for this application?",
                    rationale="Essential for designing user workflows and access controls.",
                    priority=QuestionPriority.HIGH,
                )
            )
            q_id += 1

        if not context.platforms and q_id <= 10:
            questions.append(
                ClarificationQuestion(
                    id=q_id,
                    question="What are the target deployment platforms (e.g. Web, Mobile, Desktop, Cloud)?",
                    rationale="Determines technology stack and infrastructure boundaries.",
                    priority=QuestionPriority.HIGH,
                )
            )
            q_id += 1

        # Sort questions by priority: HIGH -> MEDIUM -> LOW
        priority_weights = {QuestionPriority.HIGH: 0, QuestionPriority.MEDIUM: 1, QuestionPriority.LOW: 2}
        questions.sort(key=lambda q: priority_weights[q.priority])

        # Re-assign IDs 1..N
        for idx, q in enumerate(questions, start=1):
            q.id = idx

        # Limit to 10 questions max
        final_questions = questions[:10]

        # Determine Readiness Decision
        has_blocking_questions = any(q.priority in (QuestionPriority.HIGH, QuestionPriority.MEDIUM) for q in final_questions)

        if raw_prompt_length < 15 or confidence < 0.40:
            readiness = ReadinessStatus.INSUFFICIENT_INFORMATION
        elif confidence >= 0.80 and not has_blocking_questions:
            readiness = ReadinessStatus.READY
        else:
            readiness = ReadinessStatus.NEEDS_CLARIFICATION

        logger.info(f"Readiness decision: {readiness.value} (Confidence: {confidence}, Questions: {len(final_questions)})")
        return final_questions, readiness, confidence
