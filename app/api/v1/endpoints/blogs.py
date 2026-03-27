from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.blog import BlogListResponse, BlogPostResponse
from app.services import blog_service

router = APIRouter()


@router.get("", response_model=BlogListResponse)
async def list_posts(
    category: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    posts, total = await blog_service.get_all_posts(
        db, published_only=True, category=category, skip=skip, limit=limit
    )
    return BlogListResponse(
        posts=[BlogPostResponse.model_validate(p) for p in posts],
        total=total,
    )


@router.get("/{slug}", response_model=BlogPostResponse)
async def get_post(slug: str, db: AsyncSession = Depends(get_db)):
    post = await blog_service.get_post_by_slug(db, slug)
    if post is None:
        raise HTTPException(status_code=404, detail="Blog post not found")

    # Increment view count
    await blog_service.increment_view_count(db, slug)

    # ✅ FIX HERE
    await db.refresh(post)

    return BlogPostResponse(
        id=post.id,
        title=post.title,
        slug=post.slug,
        content=post.content,
        excerpt=post.excerpt,
        cover_image_url=post.cover_image_url,
        tags=post.tags,
        category=post.category,
        is_published=post.is_published,
        views_count=post.views_count,
        reading_time_minutes=post.reading_time_minutes,
        published_at=post.published_at,
        created_at=post.created_at,
        updated_at=post.updated_at,
    )