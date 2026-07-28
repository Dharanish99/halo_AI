"""FastAPI application factory for Halo Studio REST API.

Run with:
    uv run uvicorn app.api.server:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, dashboard, pipeline, decisions, technology, blueprint, memory, mcp, projects

app = FastAPI(
    title="Halo AI — Studio API",
    description="REST API layer for Halo Studio frontend. All capabilities route through HaloCapabilityEngine.",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS — allow Next.js dev server and production builds
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Mount route groups
app.include_router(health.router, prefix="/api/v1", tags=["system"])
app.include_router(dashboard.router, prefix="/api/v1", tags=["dashboard"])
app.include_router(pipeline.router, prefix="/api/v1", tags=["pipeline"])
app.include_router(decisions.router, prefix="/api/v1", tags=["decisions"])
app.include_router(technology.router, prefix="/api/v1", tags=["technology"])
app.include_router(blueprint.router, prefix="/api/v1", tags=["blueprint"])
app.include_router(memory.router, prefix="/api/v1", tags=["memory"])
app.include_router(mcp.router, prefix="/api/v1", tags=["mcp"])
app.include_router(projects.router, prefix="/api/v1", tags=["projects"])







@app.get("/", include_in_schema=False)
async def root() -> dict:
    return {"service": "Halo AI Studio API", "docs": "/api/docs"}
