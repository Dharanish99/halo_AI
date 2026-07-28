"""LLM Client compatibility bridge delegating to the Intelligence Layer."""

from typing import Any, Optional
from loguru import logger
from app.config import get_settings, Settings
from app.intelligence import ModelRouter, Prompt, ModelRole, IntelligenceError


class LLMClient:
    """Backward-compatible LLM Client delegating calls to Intelligence Layer ModelRouter."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        """Initialize LLM Client using Settings and Intelligence ModelRouter."""
        self.settings = settings or get_settings()
        self.router = ModelRouter(
            api_key=self.settings.OLLAMA_API_KEY,
            base_url=self.settings.OLLAMA_BASE_URL,
        )
        logger.info(f"Initialized LLMClient (delegating to ModelRouter with model target '{self.settings.MODEL}').")

    def generate(self, prompt: str, role: str = "primary", **kwargs: Any) -> str:
        """Generate text using ModelRouter from the Intelligence Layer.

        Args:
            prompt: Text prompt string.
            role: Target role string or ModelRole Enum.
            **kwargs: Extra parameters passed to router.

        Returns:
            str: Generated completion text.
        """
        if not prompt or not prompt.strip():
            raise ValueError("Prompt must not be empty.")

        try:
            response = self.router.generate(role=role, prompt=Prompt(user_prompt=prompt), **kwargs)
            return response.content
        except IntelligenceError as err:
            logger.error(f"Intelligence layer error: {err}")
            raise RuntimeError(f"LLM generation failed: {err}") from err
