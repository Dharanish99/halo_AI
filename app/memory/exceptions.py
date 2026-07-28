"""Typed exceptions for Memory and Knowledge Graph Engine."""

from app.intelligence.exceptions import IntelligenceError


class MemoryError(IntelligenceError):
    """Base exception for Memory Engine errors."""
    pass


class KnowledgeExtractionError(MemoryError):
    """Raised when extracting architectural patterns or lessons learned fails."""
    pass


class GraphConstructionError(MemoryError):
    """Raised when constructing knowledge graph nodes or edges fails."""
    pass


class DuplicateKnowledgeError(MemoryError):
    """Raised when duplicate knowledge insertion occurs illegally."""
    pass
