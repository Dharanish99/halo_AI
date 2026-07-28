"""Typed exceptions for Architecture Decision Engine."""

from app.intelligence.exceptions import IntelligenceError


class DecisionError(IntelligenceError):
    """Base exception for Architecture Decision Engine errors."""
    pass


class ADRValidationError(DecisionError):
    """Raised when an ADR or DecisionSet fails validation checks."""
    pass


class DecisionConflictError(DecisionError):
    """Raised when conflicting ADR decisions are detected."""
    pass


class DecisionCoverageError(DecisionError):
    """Raised when major subsystems or open decisions lack supporting ADRs."""
    pass
