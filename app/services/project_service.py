"""CRUD operations for projects."""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


async def get_all_projects(
    db: AsyncSession,
    category: Optional[str] = None,
    featured_only: bool = False,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Project], int]:
    """Return projects with optional filtering."""
    stmt = select(Project)
    count_stmt = select(func.count(Project.id))

    if category:
        stmt = stmt.where(Project.category == category)
        count_stmt = count_stmt.where(Project.category == category)
    if featured_only:
        stmt = stmt.where(Project.is_featured == True)
        count_stmt = count_stmt.where(Project.is_featured == True)

    stmt = stmt.order_by(Project.display_order.asc(), Project.created_at.desc())
    stmt = stmt.offset(skip).limit(limit)

    result = await db.execute(stmt)
    projects = list(result.scalars().all())

    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    return projects, total


async def get_project_by_slug(db: AsyncSession, slug: str) -> Optional[Project]:
    stmt = select(Project).where(Project.slug == slug)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_project_by_id(db: AsyncSession, project_id: uuid.UUID) -> Optional[Project]:
    stmt = select(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_project(db: AsyncSession, data: ProjectCreate) -> Project:
    project = Project(**data.model_dump())
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return project


async def update_project(
    db: AsyncSession, project_id: uuid.UUID, data: ProjectUpdate
) -> Optional[Project]:
    project = await get_project_by_id(db, project_id)
    if project is None:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(project, key, value)
    await db.flush()
    await db.refresh(project)
    return project


async def delete_project(db: AsyncSession, project_id: uuid.UUID) -> bool:
    stmt = delete(Project).where(Project.id == project_id)
    result = await db.execute(stmt)
    return result.rowcount > 0