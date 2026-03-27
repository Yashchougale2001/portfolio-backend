"""Analytics tracking and reporting."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select, func, text, cast, Date
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import AnalyticsEvent
from app.schemas.analytics import AnalyticsSummary


async def track_event(
    db: AsyncSession,
    event_type: str,
    page: Optional[str] = None,
    metadata: Optional[dict] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    session_id: Optional[str] = None,
    referrer: Optional[str] = None,
) -> None:
    event = AnalyticsEvent(
        event_type=event_type,
        page=page,
        metadata_=metadata,
        ip_address=ip_address,
        user_agent=user_agent,
        session_id=session_id,
        referrer=referrer,
    )
    db.add(event)
    await db.flush()


async def get_analytics_summary(
    db: AsyncSession,
    days: int = 30,
) -> AnalyticsSummary:
    """Build an analytics summary for the admin dashboard."""
    since = datetime.now(timezone.utc) - timedelta(days=days)

    # Total visits
    total_visits_q = await db.execute(
        select(func.count(AnalyticsEvent.id)).where(
            AnalyticsEvent.event_type == "page_view",
            AnalyticsEvent.created_at >= since,
        )
    )
    total_visits = total_visits_q.scalar() or 0

    # Unique sessions
    unique_sessions_q = await db.execute(
        select(func.count(func.distinct(AnalyticsEvent.session_id))).where(
            AnalyticsEvent.created_at >= since,
            AnalyticsEvent.session_id.isnot(None),
        )
    )
    unique_sessions = unique_sessions_q.scalar() or 0

    # Project views
    proj_views_q = await db.execute(
        select(func.count(AnalyticsEvent.id)).where(
            AnalyticsEvent.event_type == "project_view",
            AnalyticsEvent.created_at >= since,
        )
    )
    total_project_views = proj_views_q.scalar() or 0

    # Blog views
    blog_views_q = await db.execute(
        select(func.count(AnalyticsEvent.id)).where(
            AnalyticsEvent.event_type == "blog_view",
            AnalyticsEvent.created_at >= since,
        )
    )
    total_blog_views = blog_views_q.scalar() or 0

    # Chatbot queries
    chat_q = await db.execute(
        select(func.count(AnalyticsEvent.id)).where(
            AnalyticsEvent.event_type == "chatbot_query",
            AnalyticsEvent.created_at >= since,
        )
    )
    total_chatbot_queries = chat_q.scalar() or 0

    # Top pages
    top_pages_q = await db.execute(
        select(
            AnalyticsEvent.page,
            func.count(AnalyticsEvent.id).label("count"),
        )
        .where(
            AnalyticsEvent.event_type == "page_view",
            AnalyticsEvent.created_at >= since,
            AnalyticsEvent.page.isnot(None),
        )
        .group_by(AnalyticsEvent.page)
        .order_by(func.count(AnalyticsEvent.id).desc())
        .limit(10)
    )
    top_pages = [{"page": row[0], "count": row[1]} for row in top_pages_q.all()]

    # Visits by day
    visits_by_day_q = await db.execute(
        select(
            cast(AnalyticsEvent.created_at, Date).label("date"),
            func.count(AnalyticsEvent.id).label("count"),
        )
        .where(
            AnalyticsEvent.event_type == "page_view",
            AnalyticsEvent.created_at >= since,
        )
        .group_by(cast(AnalyticsEvent.created_at, Date))
        .order_by(cast(AnalyticsEvent.created_at, Date))
    )
    visits_by_day = [
        {"date": str(row[0]), "count": row[1]} for row in visits_by_day_q.all()
    ]

    # Top projects
    top_projects_q = await db.execute(
        select(
            AnalyticsEvent.page,
            func.count(AnalyticsEvent.id).label("count"),
        )
        .where(
            AnalyticsEvent.event_type == "project_view",
            AnalyticsEvent.created_at >= since,
        )
        .group_by(AnalyticsEvent.page)
        .order_by(func.count(AnalyticsEvent.id).desc())
        .limit(10)
    )
    top_projects = [{"project": row[0], "count": row[1]} for row in top_projects_q.all()]

    return AnalyticsSummary(
        total_visits=total_visits,
        unique_sessions=unique_sessions,
        total_project_views=total_project_views,
        total_blog_views=total_blog_views,
        total_chatbot_queries=total_chatbot_queries,
        top_pages=top_pages,
        visits_by_day=visits_by_day,
        top_projects=top_projects,
    )