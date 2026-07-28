"""Typed exceptions for Reflection Engine."""

from app.intelligence.exceptions import IntelligenceError


class ReflectionError(IntelligenceError):
    """Base exception for Reflection Engine errors."""
    pass


class ReflectionValidationError(ReflectionError):
    """Raised when a ReflectionReport fails validation checks."""
    pass


class ReflectionCoverageError(ReflectionError):
    """Raised when artifact review coverage is incomplete."""
    pass


class ConsistencyError(ReflectionError):
    """Raised when major architectural contradictions or inconsistencies are detected."""
    pass
