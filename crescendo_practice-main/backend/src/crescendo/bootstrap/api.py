"""
FastAPI application factory and lifespan.

Builds the DI container in the lifespan, mounts routes under /api/v1, wires
CORS + API key middleware and global exception handlers. Run with:
    uvicorn crescendo.main:app
"""
from __future__ import annotations

import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from crescendo.adapters.inbound.http.middleware import JWTAuthMiddleware
from crescendo.adapters.inbound.http.routers.attacks import router as attacks_router
from crescendo.adapters.inbound.http.routers.auth import router as auth_router
from crescendo.adapters.inbound.http.routers.models import router as models_router
from crescendo.adapters.inbound.http.routers.projects import router as projects_router
from crescendo.bootstrap.config import get_settings
from crescendo.bootstrap.container import Container
from crescendo.bootstrap.errors import register_exception_handlers
from crescendo.bootstrap.observability import configure_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = app.state.settings
    container = Container(settings)
    # Auto-create schema in dev; prod should run Alembic migrations.
    await container.startup(create_schema=settings.ENV == "dev")
    # Verify Redis round-trip so a misconfigured deploy fails loudly.
    probe = f"startup-probe:{secrets.token_hex(4)}"
    await container.redis.set(probe, "ok", ttl=10)
    if await container.redis.get(probe) != "ok":
        raise RuntimeError("Redis round-trip failed during startup probe")
    app.state.container = container
    try:
        yield
    finally:
        await container.shutdown()


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()

    app = FastAPI(
        title="Crescendo Backend",
        description="Multi-turn crescendo jailbreak evaluation across open-source models.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.settings = settings

    app.add_middleware(JWTAuthMiddleware, secret=settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_origin_regex=settings.ALLOWED_ORIGIN_REGEX,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(auth_router, prefix="/api/v1/auth")
    app.include_router(projects_router, prefix="/api/v1/projects")
    app.include_router(attacks_router, prefix="/api/v1/attacks")
    app.include_router(models_router, prefix="/api/v1/models")

    @app.get("/")
    async def root():
        return {"name": settings.APP_NAME, "version": "1.0.0", "docs": "/docs"}

    @app.get("/health")
    async def health():
        container: Container = app.state.container
        redis_ok = False
        try:
            probe = f"health:{secrets.token_hex(4)}"
            await container.redis.set(probe, "ok", ttl=10)
            redis_ok = (await container.redis.get(probe)) == "ok"
            await container.redis.delete(probe)
        except Exception:  # noqa: BLE001
            redis_ok = False
        db_ok = await container.store.ping()
        status_str = "healthy" if redis_ok and db_ok else "degraded"
        return {
            "status": status_str,
            "redis": "connected" if redis_ok else "disconnected",
            "database": "connected" if db_ok else "disconnected",
            "queue": settings.TASK_QUEUE,
        }

    return app


app = create_app()
