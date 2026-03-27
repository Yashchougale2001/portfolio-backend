"""Load portfolio data into LangChain Document objects for RAG indexing."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from langchain.schema import Document
from loguru import logger

from app.models.project import Project
from app.models.blog import BlogPost
from app.models.resume import ResumeData
from app.models.chatbot import ChatbotDocument


async def load_all_documents(db: AsyncSession) -> list[Document]:
    """Aggregate all portfolio content into a flat list of Documents."""
    docs: list[Document] = []

    # ── Resume ──
    result = await db.execute(select(ResumeData).where(ResumeData.is_active == True))
    for resume in result.scalars().all():
        text = (
            f"Name: {resume.full_name}\n"
            f"Title: {resume.title}\n"
            f"Summary: {resume.summary}\n"
            f"Experience: {_format_json_list(resume.experience)}\n"
            f"Education: {_format_json_list(resume.education)}\n"
            f"Skills: {_format_skills(resume.skills)}\n"
            f"Certifications: {_format_json_list(resume.certifications)}\n"
            f"Contact: {_format_contact(resume.contact_info)}"
        )
        docs.append(
            Document(page_content=text, metadata={"source": "resume", "type": "resume"})
        )

    # ── Projects ──
    result = await db.execute(select(Project))
    for proj in result.scalars().all():
        text = (
            f"Project: {proj.title}\n"
            f"Description: {proj.short_description}\n"
            f"Details: {proj.long_description or ''}\n"
            f"Tech Stack: {', '.join(proj.tech_stack)}\n"
            f"Category: {proj.category}\n"
            f"Key Features: {', '.join(proj.key_features)}\n"
            f"Challenges: {proj.challenges or ''}\n"
            f"System Design: {proj.system_design or ''}\n"
            f"GitHub: {proj.github_url or 'N/A'}\n"
            f"Live Demo: {proj.live_url or 'N/A'}"
        )
        docs.append(
            Document(
                page_content=text,
                metadata={"source": "project", "type": "project", "title": proj.title},
            )
        )

    # ── Blog posts ──
    result = await db.execute(
        select(BlogPost).where(BlogPost.is_published == True)
    )
    for post in result.scalars().all():
        text = (
            f"Blog: {post.title}\n"
            f"Category: {post.category}\n"
            f"Tags: {', '.join(post.tags)}\n"
            f"Content: {post.content[:3000]}"
        )
        docs.append(
            Document(
                page_content=text,
                metadata={"source": "blog", "type": "blog", "title": post.title},
            )
        )

    # ── Custom chatbot documents ──
    result = await db.execute(
        select(ChatbotDocument).where(ChatbotDocument.is_active == True)
    )
    for cdoc in result.scalars().all():
        docs.append(
            Document(
                page_content=f"{cdoc.title}\n{cdoc.content}",
                metadata={
                    "source": "custom",
                    "type": cdoc.doc_type,
                    "title": cdoc.title,
                },
            )
        )

    logger.info("Loaded {} documents for RAG indexing", len(docs))
    return docs


def _format_json_list(items: list) -> str:
    parts = []
    for item in items:
        if isinstance(item, dict):
            parts.append(", ".join(f"{k}: {v}" for k, v in item.items()))
        else:
            parts.append(str(item))
    return "; ".join(parts)


def _format_skills(skills: dict) -> str:
    parts = []
    for category, skill_list in skills.items():
        if isinstance(skill_list, list):
            parts.append(f"{category}: {', '.join(skill_list)}")
        else:
            parts.append(f"{category}: {skill_list}")
    return "; ".join(parts)


def _format_contact(contact: dict) -> str:
    return ", ".join(f"{k}: {v}" for k, v in contact.items())