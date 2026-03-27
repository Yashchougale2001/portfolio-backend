from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chatbot import ChatQueryRequest, ChatQueryResponse
from app.services.analytics_service import track_event

router = APIRouter()


@router.post("/query", response_model=ChatQueryResponse)
async def chat_query(body: ChatQueryRequest, request: Request, db: AsyncSession = Depends(get_db)):
    from app.ai.rag_engine import rag_engine

    # Track the chatbot query
    await track_event(
        db,
        event_type="chatbot_query",
        page="/chatbot",
        metadata={"query": body.query[:200]},
        ip_address=request.client.host if request.client else None,
        session_id=body.session_id,
    )

    result = await rag_engine.query(body.query)
    return result