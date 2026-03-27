"""Lightweight middleware that tracks every incoming request as a page_view."""

from __future__ import annotations

import uuid
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from loguru import logger

from app.database import AsyncSessionLocal
from app.models.analytics import AnalyticsEvent


class AnalyticsMiddleware(BaseHTTPMiddleware):
    """Auto-track page views for non-API-doc endpoints."""

    SKIP_PATHS = {"/docs", "/redoc", "/openapi.json", "/api/v1/health"}

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        response = await call_next(request)

        # Only track successful GET requests to meaningful pages
        path = request.url.path
        if (
            request.method == "GET"
            and response.status_code < 400
            and path not in self.SKIP_PATHS
            and not path.startswith("/static")
        ):
            try:
                async with AsyncSessionLocal() as session:
                    event = AnalyticsEvent(
                        event_type="page_view",
                        page=path,
                        ip_address=request.client.host if request.client else None,
                        user_agent=request.headers.get("user-agent", "")[:500],
                        session_id=request.cookies.get("session_id"),
                        referrer=request.headers.get("referer"),
                    )
                    session.add(event)
                    await session.commit()
            except Exception as e:
                logger.warning("Analytics tracking failed: {}", e)

        return response