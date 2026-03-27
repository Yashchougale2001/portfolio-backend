from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    short_description: str = Field(..., max_length=500)
    long_description: Optional[str] = None
    tech_stack: list[str] = []
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    image_url: Optional[str] = None
    architecture_diagram_url: Optional[str] = None
    challenges: Optional[str] = None
    key_features: list[str] = []
    performance_metrics: Optional[dict] = None
    system_design: Optional[str] = None
    category: str = "fullstack"
    is_featured: bool = False
    display_order: int = 0


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    short_description: Optional[str] = None
    long_description: Optional[str] = None
    tech_stack: Optional[list[str]] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    image_url: Optional[str] = None
    architecture_diagram_url: Optional[str] = None
    challenges: Optional[str] = None
    key_features: Optional[list[str]] = None
    performance_metrics: Optional[dict] = None
    system_design: Optional[str] = None
    category: Optional[str] = None
    is_featured: Optional[bool] = None
    display_order: Optional[int] = None


class ProjectResponse(ProjectBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListResponse(BaseModel):
    projects: list[ProjectResponse]
    total: int