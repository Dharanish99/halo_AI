"""Strongly typed LLMResponse object for Intelligence Layer outputs."""

from typing import Optional, Dict
from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    """Token usage details for LLM execution."""

    prompt_tokens: int = Field(default=0, description="Tokens used in prompt.")
    completion_tokens: int = Field(default=0, description="Tokens used in completion.")
    total_tokens: int = Field(default=0, description="Total tokens consumed.")


class LLMResponse(BaseModel):
    """Standardized response returned by Intelligence Layer."""

    content: str = Field(..., description="Generated text output.")
    model: str = Field(..., description="Model identifier used for generation.")
    provider: str = Field(default="ollama_cloud", description="LLM Provider name.")
    tokens: TokenUsage = Field(default_factory=TokenUsage, description="Token consumption metadata.")
    latency: float = Field(default=0.0, description="Execution duration in seconds.")
    finish_reason: Optional[str] = Field(default="stop", description="Reason completion finished.")
