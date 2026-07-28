"""Typed exception hierarchy for the Halo AI Intelligence Layer."""

class IntelligenceError(Exception):
    """Base exception for all Intelligence Layer errors."""
    pass


class ProviderUnavailableError(IntelligenceError):
    """Raised when the LLM provider is unreachable or returning connection errors."""
    pass


class ModelNotConfiguredError(IntelligenceError):
    """Raised when a requested role or model is missing from the configuration."""
    pass


class ModelTimeoutError(IntelligenceError):
    """Raised when an LLM generation request times out."""
    pass


class GenerationFailedError(IntelligenceError):
    """Raised when an LLM generation request fails due to provider or generation errors."""
    pass
