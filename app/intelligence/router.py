"""ModelRouter selecting appropriate model and delegating to LLMClient."""

from typing import Optional, Any
from loguru import logger

from app.intelligence.prompt import Prompt
from app.intelligence.response import LLMResponse
from app.intelligence.config import (
    ModelRole,
    IntelligenceConfig,
    load_intelligence_config,
)
from app.intelligence.client import LLMClient
from app.intelligence.exceptions import ModelNotConfiguredError


class ModelRouter:
    """Router mapping high-level logical roles to specific LLM models and executing requests."""

    def __init__(
        self,
        config: Optional[IntelligenceConfig] = None,
        llm_client: Optional[LLMClient] = None,
        api_key: str = "",
        base_url: str = "",
    ) -> None:
        """Initialize ModelRouter with model registry configuration."""
        from app.config import get_settings
        settings = get_settings()

        self.config = config or load_intelligence_config()
        self.api_key = api_key or settings.OLLAMA_API_KEY
        self.base_url = base_url or settings.OLLAMA_BASE_URL or self.config.provider.base_url

        # Initialize LLMClient if not explicitly provided
        self.client = llm_client or LLMClient(
            provider_config=self.config.provider,
            api_key=self.api_key,
            base_url=self.base_url,
        )
        logger.debug("Initialized ModelRouter.")

    def get_role_model(self, role: ModelRole | str) -> str:
        """Retrieve configured model name for a role."""
        try:
            role_enum = ModelRole.from_str(role)
        except ValueError as err:
            raise ModelNotConfiguredError(f"Role '{role}' is invalid.") from err

        role_spec = self.config.get_role_spec(role_enum)
        return role_spec.model

    def generate(
        self,
        role: ModelRole | str = ModelRole.PRIMARY,
        prompt: Prompt | str = "",
        **kwargs: Any,
    ) -> LLMResponse:
        """Route generation request to the model assigned to the given role.

        Args:
            role: ModelRole Enum or role string (e.g. ModelRole.PLANNER or "planner").
            prompt: Prompt instance or raw prompt text string.
            **kwargs: Overrides passed to LLMClient.

        Returns:
            LLMResponse: Structured response containing content and execution metadata.
        """
        # Validate role
        try:
            role_enum = ModelRole.from_str(role)
        except ValueError as err:
            raise ModelNotConfiguredError(f"Role '{role}' is not configured.") from err

        # Normalize prompt
        prompt_obj = Prompt.from_value(prompt)

        # Retrieve role specification
        role_spec = self.config.get_role_spec(role_enum)

        logger.info(f"Routing task for role '{role_enum.value}' -> model '{role_spec.model}'")

        # Execute generation via LLMClient
        return self.client.execute(prompt=prompt_obj, role_spec=role_spec, role_name=role_enum.value, **kwargs)
