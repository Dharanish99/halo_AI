"""Typed exceptions for Technology Selection Engine."""

from app.intelligence.exceptions import IntelligenceError


class TechnologySelectionError(IntelligenceError):
    """Base exception for Technology Selection Engine errors."""
    pass


class CompatibilityError(TechnologySelectionError):
    """Raised when incompatible technology combinations are detected."""
    pass


class VersionConflictError(TechnologySelectionError):
    """Raised when conflicting technology versions or strategies are specified."""
    pass


class TechnologyCoverageError(TechnologySelectionError):
    """Raised when essential technology stack categories are missing."""
    pass
