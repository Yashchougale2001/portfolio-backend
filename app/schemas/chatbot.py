from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ChatQueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class ChatQueryResponse(BaseModel):
    answer: str
    sources: list[dict] = []
    intent: str = "general"
    confidence: float = 0.0


class ChatbotDocumentCreate(BaseModel):
    title: str
    content: str
    doc_type: str  # resume | project | blog | custom
    metadata: Optional[dict] = None


class ChatbotDocumentResponse(BaseModel):
    id: uuid.UUID
    title: str
    doc_type: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}