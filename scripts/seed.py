"""
Production seed script with:
  - Idempotent execution (safe to run multiple times)
  - Data validation
  - Blog post seeding
  - Colored logging
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, func
from loguru import logger

from app.config import settings
from app.database import AsyncSessionLocal, engine
from app.models import (
    Base,
    User,
    Project,
    BlogPost,
    ResumeData,
    ChatbotDocument,
)
from app.utils.security import hash_password
from app.utils.helpers import slugify, estimate_reading_time

SEED_FILE = Path(__file__).resolve().parent.parent / "data" / "seed_data.json"
BLOG_SEED_FILE = Path(__file__).resolve().parent.parent / "data" / "seed_blogs.json"


async def count_rows(db, model):
    result = await db.execute(select(func.count()).select_from(model))
    return result.scalar() or 0


async def seed_admin(db):
    existing = await db.execute(
        select(User).where(User.email == settings.ADMIN_EMAIL)
    )
    if existing.scalar_one_or_none():
        logger.info("  ⏭  Admin user already exists — skipping")
        return

    admin = User(
        email=settings.ADMIN_EMAIL,
        username=settings.ADMIN_USERNAME,
        hashed_password=hash_password(settings.ADMIN_PASSWORD),
        is_admin=True,
        is_active=True,
    )
    db.add(admin)
    await db.flush()
    logger.info("  ✅ Admin user created: {}", settings.ADMIN_EMAIL)


async def seed_resume(db, data: dict):
    if await count_rows(db, ResumeData) > 0:
        logger.info("  ⏭  Resume data exists — skipping")
        return

    resume_data = data.get("resume")
    if not resume_data:
        logger.warning("  ⚠  No resume data in seed file")
        return

    resume = ResumeData(**resume_data, is_active=True)
    db.add(resume)
    await db.flush()
    logger.info("  ✅ Resume data seeded for: {}", resume_data.get("full_name"))


async def seed_projects(db, data: dict):
    if await count_rows(db, Project) > 0:
        logger.info("  ⏭  Projects exist — skipping")
        return

    projects = data.get("projects", [])
    for proj_data in projects:
        project = Project(**proj_data)
        db.add(project)

    await db.flush()
    logger.info("  ✅ {} projects seeded", len(projects))


async def seed_chatbot_documents(db, data: dict):
    if await count_rows(db, ChatbotDocument) > 0:
        logger.info("  ⏭  Chatbot documents exist — skipping")
        return

    docs = data.get("chatbot_documents", [])
    for doc_data in docs:
        doc = ChatbotDocument(**doc_data, is_active=True)
        db.add(doc)

    await db.flush()
    logger.info("  ✅ {} chatbot documents seeded", len(docs))


async def seed_blogs(db):
    if await count_rows(db, BlogPost) > 0:
        logger.info("  ⏭  Blog posts exist — skipping")
        return

    if not BLOG_SEED_FILE.exists():
        logger.info("  ⏭  No blog seed file found — skipping")
        return

    blogs = json.loads(BLOG_SEED_FILE.read_text())
    from datetime import datetime, timezone

    for blog_data in blogs:
        blog_data["reading_time_minutes"] = estimate_reading_time(
            blog_data.get("content", "")
        )
        if blog_data.get("is_published"):
            blog_data["published_at"] = datetime.now(timezone.utc)

        post = BlogPost(**blog_data)
        db.add(post)

    await db.flush()
    logger.info("  ✅ {} blog posts seeded", len(blogs))


async def seed():
    """Main seed entry point."""
    logger.info("🌱 Starting database seed...")

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("📋 Database tables verified")

    # Load seed file
    if not SEED_FILE.exists():
        logger.error("❌ Seed file not found: {}", SEED_FILE)
        return

    data = json.loads(SEED_FILE.read_text())

    async with AsyncSessionLocal() as db:
        try:
            await seed_admin(db)
            await seed_resume(db, data)
            await seed_projects(db, data)
            await seed_chatbot_documents(db, data)
            await seed_blogs(db)

            await db.commit()
            logger.info("🎉 Database seeding complete!")

            # Print summary
            for model, name in [
                (User, "Users"),
                (Project, "Projects"),
                (BlogPost, "Blog Posts"),
                (ResumeData, "Resume Records"),
                (ChatbotDocument, "Chatbot Docs"),
            ]:
                count = await count_rows(db, model)
                logger.info("   {} → {} rows", name, count)

        except Exception as e:
            await db.rollback()
            logger.error("❌ Seeding failed: {}", e)
            raise


if __name__ == "__main__":
    asyncio.run(seed())