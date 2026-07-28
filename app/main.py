"""FastAPI Web Application Foundation for Halo AI."""

import sys
from fastapi import FastAPI
from loguru import logger
from app import __version__
from app.config import get_settings
from app.intelligence import ModelRouter, ModelRole

# Configure Loguru logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:LOWERCASE}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
)

app = FastAPI(
    title="Halo AI",
    description="AI Project Architect - Milestone 02: Intelligence Layer",
    version=__version__,
)


@app.on_event("startup")
def startup_event():
    """Lifecycle startup handler."""
    logger.info(f"Starting Halo AI Application v{__version__} with Intelligence Layer.")


@app.get("/")
def root():
    """Root endpoint returning basic system information."""
    return {
        "status": "online",
        "service": "Halo AI",
        "version": __version__,
        "layer": "Intelligence Layer",
    }


@app.get("/version")
def get_version():
    """Version info endpoint."""
    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )

    role_models = {role.value: router.get_role_model(role) for role in ModelRole}

    return {
        "version": __version__,
        "python_version": sys.version.split()[0],
        "roles": role_models,
    }


@app.get("/health")
def get_health():
    """Application health endpoint."""
    settings = get_settings()
    config = settings.get_intelligence_config()
    env_configured = bool(settings.OLLAMA_BASE_URL and config and config.models)
    return {
        "status": "healthy" if env_configured else "degraded",
        "provider": config.provider.default,
        "base_url": settings.OLLAMA_BASE_URL,
        "roles_count": len(config.models),
    }
