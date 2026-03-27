"""CRUD operations for blog posts."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.blog import BlogPost
from app.schemas.blog import BlogPostCreate, BlogPostUpdate
from app.utils.helpers import estimate_reading_time


async def get_all_posts(
    db: AsyncSession,
    published_only: bool = True,
    category: Optional[str] = None,
    tag: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[BlogPost], int]:
    stmt = select(BlogPost)
    count_stmt = select(func.count(BlogPost.id))

    if published_only:
        stmt = stmt.where(BlogPost.is_published == True)
        count_stmt = count_stmt.where(BlogPost.is_published == True)
    if category:
        stmt = stmt.where(BlogPost.category == category)
        count_stmt = count_stmt.where(BlogPost.category == category)

    stmt = stmt.order_by(BlogPost.published_at.desc().nulls_last(), BlogPost.created_at.desc())
    stmt = stmt.offset(skip).limit(limit)

    result = await db.execute(stmt)
    posts = list(result.scalars().all())

    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    return posts, total


async def get_post_by_slug(db: AsyncSession, slug: str) -> Optional[BlogPost]:
    stmt = select(BlogPost).where(BlogPost.slug == slug)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_post_by_id(db: AsyncSession, post_id: uuid.UUID) -> Optional[BlogPost]:
    stmt = select(BlogPost).where(BlogPost.id == post_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_post(db: AsyncSession, data: BlogPostCreate) -> BlogPost:
    post_data = data.model_dump()
    post_data["reading_time_minutes"] = estimate_reading_time(data.content)
    if data.is_published:
        post_data["published_at"] = datetime.now(timezone.utc)
    post = BlogPost(**post_data)
    db.add(post)
    await db.flush()
    await db.refresh(post)
    return post


async def update_post(
    db: AsyncSession, post_id: uuid.UUID, data: BlogPostUpdate
) -> Optional[BlogPost]:
    post = await get_post_by_id(db, post_id)
    if post is None:
        return None
    update_data = data.model_dump(exclude_unset=True)
    if "content" in update_data:
        update_data["reading_time_minutes"] = estimate_reading_time(update_data["content"])
    if update_data.get("is_published") and not post.published_at:
        update_data["published_at"] = datetime.now(timezone.utc)
    for key, value in update_data.items():
        setattr(post, key, value)
    await db.flush()
    await db.refresh(post)
    return post


async def increment_view_count(db: AsyncSession, slug: str) -> None:
    post = await get_post_by_slug(db, slug)
    if post:
        post.views_count += 1
        await db.flush()


async def delete_post(db: AsyncSession, post_id: uuid.UUID) -> bool:
    stmt = delete(BlogPost).where(BlogPost.id == post_id)
    result = await db.execute(stmt)
    return result.rowcount > 0