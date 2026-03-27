from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class TrackEventRequest(BaseModel):
    event_type: str
    page: Optional[str] = None
    metadata: Optional[dict] = None
    session_id: Optional[str] = None


class AnalyticsSummary(BaseModel):
    total_visits: int
    unique_sessions: int
    total_project_views: int
    total_blog_views: int
    total_chatbot_queries: int
    top_pages: list[dict]
    visits_by_day: list[dict]
    top_projects: list[dict]


class TrackEventResponse(BaseModel):
    status: str = "tracked"