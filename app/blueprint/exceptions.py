"""Typed exceptions for Blueprint Generation Engine."""

from app.intelligence.exceptions import IntelligenceError


class BlueprintGenerationError(IntelligenceError):
    """Base exception for Blueprint Generation Engine errors."""
    pass


class BlueprintValidationError(BlueprintGenerationError):
    """Raised when a ProjectBlueprint fails validation checks."""
    pass


class BlueprintCoverageError(BlueprintGenerationError):
    """Raised when essential blueprint sections are omitted."""
    pass


class TraceabilityError(BlueprintGenerationError):
    """Raised when provenance references (analysis_id, plan_id, decision_set_id, technology_set_id) are missing."""
    pass
