"""Configuration loader and schema definitions for Intelligence Layer."""

import os
from enum import Enum
from pathlib import Path
from typing import Dict, Optional
import yaml
from pydantic import BaseModel, Field
from loguru import logger


class ModelRole(str, Enum):
    """Supported logical roles for ModelRouter."""

    PRIMARY = "primary"
    PLANNER = "planner"
    CODING = "coding"
    REVIEWER = "reviewer"
    SUMMARY = "summary"
    ANALYZER = "analyzer"
    DECISION = "decision"
    TECHNOLOGY = "technology"
    BLUEPRINT = "blueprint"
    REFLECTION = "reflection"
    MEMORY = "memory"

    @classmethod
    def from_str(cls, value: "ModelRole | str") -> "ModelRole":
        """Coerce string or enum into a valid ModelRole."""
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            val_lower = value.strip().lower()
            for member in cls:
                if member.value == val_lower:
                    return member
        raise ValueError(f"Invalid ModelRole string: '{value}'. Valid roles: {[m.value for m in cls]}")


class RoleSpec(BaseModel):
    """Specification for a role's designated model and provider."""

    model: str = Field(default="ollama/gpt-oss:120b-cloud", description="Model string passed to LiteLLM.")
    provider: str = Field(default="ollama_cloud", description="Provider identifier.")


class ProviderConfig(BaseModel):
    """Global provider settings."""

    default: str = Field(default="ollama_cloud")
    base_url: str = Field(default="https://ollama.com")
    timeout_seconds: int = Field(default=120)
    max_retries: int = Field(default=3)


class IntelligenceConfig(BaseModel):
    """Complete Model Registry and Provider Configuration."""

    provider: ProviderConfig = Field(default_factory=ProviderConfig)
    models: Dict[ModelRole, RoleSpec] = Field(default_factory=dict)

    def get_role_spec(self, role: ModelRole | str) -> RoleSpec:
        """Fetch role specification with fallback to primary."""
        role_enum = ModelRole.from_str(role)
        if role_enum in self.models:
            return self.models[role_enum]
        if ModelRole.PRIMARY in self.models:
            return self.models[ModelRole.PRIMARY]
        return RoleSpec()


def load_intelligence_config(config_path: Optional[Path | str] = None) -> IntelligenceConfig:
    """Load model registry configuration from YAML file with graceful fallbacks."""
    if config_path is None:
        config_path = Path("config/models.yaml")
    else:
        config_path = Path(config_path)

    default_spec = RoleSpec(
        model=os.getenv("MODEL", "ollama/gpt-oss:120b-cloud"),
        provider="ollama_cloud",
    )
    fallback_models = {role: default_spec for role in ModelRole}

    if not config_path.exists():
        logger.warning(f"Config file '{config_path}' not found. Using fallback model configuration.")
        return IntelligenceConfig(models=fallback_models)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            raw_yaml = yaml.safe_load(f) or {}

        provider_data = raw_yaml.get("provider", {})
        provider_cfg = ProviderConfig(**provider_data) if provider_data else ProviderConfig()

        models_dict = {}
        raw_models = raw_yaml.get("models", {})
        for role in ModelRole:
            role_key = role.value
            if role_key in raw_models and isinstance(raw_models[role_key], dict):
                models_dict[role] = RoleSpec(**raw_models[role_key])
            else:
                models_dict[role] = default_spec

        return IntelligenceConfig(provider=provider_cfg, models=models_dict)

    except Exception as err:
        logger.error(f"Error loading YAML config from '{config_path}': {err}. Reverting to fallback config.")
        return IntelligenceConfig(models=fallback_models)
