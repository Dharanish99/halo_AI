"""Intelligence Layer Package for Halo AI."""

from app.intelligence.prompt import Prompt
from app.intelligence.response import LLMResponse, TokenUsage
from app.intelligence.exceptions import (
    IntelligenceError,
    ProviderUnavailableError,
    ModelNotConfiguredError,
    ModelTimeoutError,
    GenerationFailedError,
)
from app.intelligence.config import (
    ModelRole,
    RoleSpec,
    ProviderConfig,
    IntelligenceConfig,
    load_intelligence_config,
)
from app.intelligence.client import LLMClient
from app.intelligence.router import ModelRouter

__all__ = [
    "Prompt",
    "LLMResponse",
    "TokenUsage",
    "IntelligenceError",
    "ProviderUnavailableError",
    "ModelNotConfiguredError",
    "ModelTimeoutError",
    "GenerationFailedError",
    "ModelRole",
    "RoleSpec",
    "ProviderConfig",
    "IntelligenceConfig",
    "load_intelligence_config",
    "LLMClient",
    "ModelRouter",
]
