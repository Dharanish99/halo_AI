"""Typed exceptions for Architecture Planning Engine."""

from app.intelligence.exceptions import IntelligenceError


class PlanningError(IntelligenceError):
    """Base exception for Architecture Planning Engine errors."""
    pass


class IncompleteAnalysisError(PlanningError):
    """Raised when trying to plan an unvalidated or non-READY ProjectContext."""
    pass


class InvalidPlanningResultError(PlanningError):
    """Raised when the LLM returns invalid or unparseable architectural JSON output."""
    pass


class PlanningValidationError(PlanningError):
    """Raised when a DraftArchitecturalPlan fails architectural validation checks."""
    pass
