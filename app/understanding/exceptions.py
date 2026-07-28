"""Typed exceptions for Project Understanding Engine."""

from app.intelligence.exceptions import IntelligenceError


class AnalysisError(IntelligenceError):
    """Base exception for Project Understanding Engine errors."""
    pass


class InvalidProjectDescriptionError(AnalysisError):
    """Raised when an empty or invalid project description is provided."""
    pass


class StructuredOutputError(AnalysisError):
    """Raised when the LLM returns unparseable or schema-violating JSON output."""
    pass
