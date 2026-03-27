from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BlogPostBase(BaseModel):
    title: str = Field(..., max_length=500)
    slug: str = Field(..., max_length=500)
    content: str
    excerpt: Optional[str] = None
    cover_image_url: Optional[str] = None
    tags: list[str] = []
    category: str = "general"
    is_published: bool = False
    reading_time_minutes: int = 1


class BlogPostCreate(BlogPostBase):
    pass


class BlogPostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    excerpt: Optional[str] = None
    cover_image_url: Optional[str] = None
    tags: Optional[list[str]] = None
    category: Optional[str] = None
    is_published: Optional[bool] = None
    reading_time_minutes: Optional[int] = None


class BlogPostResponse(BlogPostBase):
    id: uuid.UUID
    views_count: int
    published_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BlogListResponse(BaseModel):
    posts: list[BlogPostResponse]
    total: int