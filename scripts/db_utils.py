"""
Database utility commands:
  python scripts/db_utils.py reset     — Drop all tables and re-seed
  python scripts/db_utils.py status    — Show table row counts
  python scripts/db_utils.py migrate   — Run Alembic migrations
  python scripts/db_utils.py backup    — Export data to JSON
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select, func, text
from loguru import logger

from app.config import settings
from app.database import AsyncSessionLocal, engine
from app.models import (
    Base, User, Project, BlogPost,
    ResumeData, ChatbotDocument, AnalyticsEvent, ContactMessage,
)


MODELS = [
    ("users", User),
    ("projects", Project),
    ("blog_posts", BlogPost),
    ("resume_data", ResumeData),
    ("chatbot_documents", ChatbotDocument),
    ("analytics_events", AnalyticsEvent),
    ("contact_messages", ContactMessage),
]


async def show_status():
    """Print row counts for every table."""
    logger.info("📊 Database Status")
    logger.info("   Database: {}", settings.DATABASE_URL.split("@")[-1])
    async with AsyncSessionLocal() as db:
        for name, model in MODELS:
            result = await db.execute(select(func.count()).select_from(model))
            count = result.scalar() or 0
            logger.info("   {:25s} → {:>5d} rows", name, count)


async def reset_database():
    """Drop all tables, recreate, and re-seed."""
    logger.warning("⚠️  DROPPING ALL TABLES")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    logger.info("   Tables dropped")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("   Tables recreated")

    from scripts.seed import seed
    await seed()


async def backup_data():
    """Export all data to a timestamped JSON file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    filepath = backup_dir / f"backup_{timestamp}.json"

    backup = {}
    async with AsyncSessionLocal() as db:
        # Projects
        result = await db.execute(select(Project))
        projects = result.scalars().all()
        backup["projects"] = [
            {
                "title": p.title,
                "slug": p.slug,
                "short_description": p.short_description,
                "long_description": p.long_description,
                "tech_stack": p.tech_stack,
                "github_url": p.github_url,
                "live_url": p.live_url,
                "category": p.category,
                "is_featured": p.is_featured,
                "display_order": p.display_order,
                "key_features": p.key_features,
                "challenges": p.challenges,
                "system_design": p.system_design,
                "performance_metrics": p.performance_metrics,
            }
            for p in projects
        ]

        # Blog posts
        result = await db.execute(select(BlogPost))
        posts = result.scalars().all()
        backup["blog_posts"] = [
            {
                "title": p.title,
                "slug": p.slug,
                "content": p.content,
                "excerpt": p.excerpt,
                "tags": p.tags,
                "category": p.category,
                "is_published": p.is_published,
            }
            for p in posts
        ]

    filepath.write_text(json.dumps(backup, indent=2, default=str))
    logger.info("📦 Backup saved to {}", filepath)


async def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/db_utils.py [status|reset|backup]")
        return

    cmd = sys.argv[1].lower()
    commands = {
        "status": show_status,
        "reset": reset_database,
        "backup": backup_data,
    }

    handler = commands.get(cmd)
    if handler is None:
        print(f"Unknown command: {cmd}")
        print(f"Available: {', '.join(commands.keys())}")
        return

    await handler()


if __name__ == "__main__":
    asyncio.run(main())