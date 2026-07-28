"""Prompt representation model for Intelligence Layer requests."""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class Prompt(BaseModel):
    """Strongly-typed Prompt object passed into Intelligence Layer components."""

    user_prompt: str = Field(..., description="Main user prompt content.")
    system_prompt: Optional[str] = Field(default=None, description="Optional system instruction prompt.")
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description="Sampling temperature.")
    max_tokens: Optional[int] = Field(default=None, gt=0, description="Maximum completion tokens.")

    @classmethod
    def from_value(cls, value: "Prompt | str") -> "Prompt":
        """Convert a raw string or Prompt instance into a standardized Prompt object."""
        if isinstance(value, Prompt):
            return value
        if isinstance(value, str):
            return cls(user_prompt=value)
        raise ValueError(f"Cannot convert type {type(value)} to Prompt")

    def to_messages(self) -> list[Dict[str, str]]:
        """Format prompt into standard chat messages structure."""
        messages = []
        if self.system_prompt and self.system_prompt.strip():
            messages.append({"role": "system", "content": self.system_prompt.strip()})
        messages.append({"role": "user", "content": self.user_prompt.strip()})
        return messages
