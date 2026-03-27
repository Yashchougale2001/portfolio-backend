"""Admin-protected endpoints for portfolio management."""

from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin

# Schemas
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.schemas.blog import BlogPostCreate, BlogPostUpdate, BlogPostResponse
from app.schemas.analytics import AnalyticsSummary
from app.schemas.chatbot import ChatbotDocumentCreate, ChatbotDocumentResponse
from app.schemas.resume import ResumeDataUpdate, ResumeDataResponse
from app.schemas.contact import ContactMessageResponse

# Services
from app.services import project_service, blog_service
from app.services.analytics_service import get_analytics_summary

# Models
from app.models.chatbot import ChatbotDocument
from app.models.resume import ResumeData
from app.models.contact import ContactMessage

router = APIRouter()


# ──────────────────────── PROJECTS ────────────────────────


@router.post("/projects", response_model=ProjectResponse, status_code=201)
async def admin_create_project(
    body: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    return ProjectResponse.model_validate(await project_service.create_project(db, body))


@router.put("/projects/{project_id}", response_model=ProjectResponse)
async def admin_update_project(
    project_id: uuid.UUID,
    body: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    updated = await project_service.update_project(db, project_id, body)
    if updated is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectResponse.model_validate(updated)


@router.delete("/projects/{project_id}", status_code=204)
async def admin_delete_project(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    deleted = await project_service.delete_project(db, project_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Project not found")


# ──────────────────────── BLOGS ────────────────────────


@router.post("/blogs", response_model=BlogPostResponse, status_code=201)
async def admin_create_blog(
    body: BlogPostCreate,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    return BlogPostResponse.model_validate(await blog_service.create_post(db, body))


@router.put("/blogs/{post_id}", response_model=BlogPostResponse)
async def admin_update_blog(
    post_id: uuid.UUID,
    body: BlogPostUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    updated = await blog_service.update_post(db, post_id, body)
    if updated is None:
        raise HTTPException(status_code=404, detail="Blog post not found")
    return BlogPostResponse.model_validate(updated)


@router.delete("/blogs/{post_id}", status_code=204)
async def admin_delete_blog(
    post_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    deleted = await blog_service.delete_post(db, post_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Blog post not found")


# ──────────────────────── ANALYTICS ────────────────────────


@router.get("/analytics", response_model=AnalyticsSummary)
async def admin_analytics(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    return await get_analytics_summary(db, days=days)


# ──────────────────────── RESUME ────────────────────────


@router.put("/resume", response_model=ResumeDataResponse)
async def admin_update_resume(
    body: ResumeDataUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    result = await db.execute(select(ResumeData).where(ResumeData.is_active == True).limit(1))
    resume = result.scalar_one_or_none()
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found — run seed first")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(resume, key, value)
    await db.flush()
    await db.refresh(resume)
    return ResumeDataResponse.model_validate(resume)


# ──────────────────────── CHATBOT DOCUMENTS ────────────────────────


@router.get("/chatbot/documents", response_model=list[ChatbotDocumentResponse])
async def admin_list_chatbot_docs(
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    result = await db.execute(select(ChatbotDocument).order_by(ChatbotDocument.created_at.desc()))
    return [ChatbotDocumentResponse.model_validate(d) for d in result.scalars().all()]


@router.post("/chatbot/documents", response_model=ChatbotDocumentResponse, status_code=201)
async def admin_add_chatbot_doc(
    body: ChatbotDocumentCreate,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    doc = ChatbotDocument(**body.model_dump())
    db.add(doc)
    await db.flush()
    await db.refresh(doc)
    return ChatbotDocumentResponse.model_validate(doc)


@router.delete("/chatbot/documents/{doc_id}", status_code=204)
async def admin_delete_chatbot_doc(
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    result = await db.execute(select(ChatbotDocument).where(ChatbotDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    await db.delete(doc)


@router.post("/chatbot/rebuild-index")
async def admin_rebuild_index(
    _admin: dict = Depends(require_admin),
):
    from app.ai.rag_engine import rag_engine
    count = await rag_engine.reindex()
    return {"status": "rebuilt", "documents_indexed": count}


# ──────────────────────── CONTACT MESSAGES ────────────────────────


@router.get("/messages", response_model=list[ContactMessageResponse])
async def admin_list_messages(
    unread_only: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    stmt = select(ContactMessage).order_by(ContactMessage.created_at.desc())
    if unread_only:
        stmt = stmt.where(ContactMessage.is_read == False)
    result = await db.execute(stmt)
    return [ContactMessageResponse.model_validate(m) for m in result.scalars().all()]


@router.put("/messages/{msg_id}/read")
async def admin_mark_read(
    msg_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict = Depends(require_admin),
):
    result = await db.execute(select(ContactMessage).where(ContactMessage.id == msg_id))
    msg = result.scalar_one_or_none()
    if msg is None:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.is_read = True
    await db.flush()
    return {"status": "marked_as_read"}