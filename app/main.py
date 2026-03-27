"""FastAPI application factory — bootstraps the entire backend."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1.router import api_v1_router
from app.config import settings
from app.middleware.analytics_middleware import AnalyticsMiddleware
from app.services.cache_service import cache

# ── Rate limiter setup ──
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown events."""
    logger.info("🚀 Starting {} in {} mode", settings.APP_NAME, settings.APP_ENV)

    # Initialise RAG engine (lazy — only when GROQ key present)
    if settings.GROQ_API_KEY:
        try:
            from app.ai.rag_engine import rag_engine
            await rag_engine.initialize()
            logger.info("🤖 RAG engine initialised")
        except Exception as e:
            logger.warning("RAG engine init skipped: {}", e)
    else:
        logger.warning("GROQ_API_KEY not set — chatbot disabled")

    yield

    logger.info("👋 Shutting down {}", settings.APP_NAME)
    cache.clear()


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        description="AI-native developer portfolio backend for Yash Chougale",
        version="1.0.0",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        lifespan=lifespan,
    )

    # ── Middleware (order matters — outermost first) ──
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(AnalyticsMiddleware)

    # ── Rate limiting ──
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # ── Routes ──
    app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()