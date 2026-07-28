"""Health check endpoint — GET /api/v1/health."""

from fastapi import APIRouter
from app.api.schemas import HealthResponse
from app.config import get_settings
from app.intelligence.config import load_intelligence_config

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return server health status, version, and model configuration."""
    settings = get_settings()
    config = load_intelligence_config()

    return HealthResponse(
        status="ok",
        version="0.1.0",
        provider=config.provider.default,
        model_count=len(config.models),
        base_url=settings.OLLAMA_BASE_URL,
    )
