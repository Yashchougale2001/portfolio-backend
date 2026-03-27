from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.analytics import TrackEventRequest, TrackEventResponse
from app.services.analytics_service import track_event

router = APIRouter()


@router.post("/track", response_model=TrackEventResponse)
async def track(body: TrackEventRequest, request: Request, db: AsyncSession = Depends(get_db)):
    await track_event(
        db,
        event_type=body.event_type,
        page=body.page,
        metadata=body.metadata,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent", "")[:500],
        session_id=body.session_id,
    )
    return TrackEventResponse()