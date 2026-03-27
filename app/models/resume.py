from __future__ import annotations

from sqlalchemy import Boolean, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ResumeData(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "resume_data"

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    experience: Mapped[list] = mapped_column(JSONB, default=list)
    education: Mapped[list] = mapped_column(JSONB, default=list)
    skills: Mapped[dict] = mapped_column(JSONB, default=dict)
    certifications: Mapped[list] = mapped_column(JSONB, default=list)
    contact_info: Mapped[dict] = mapped_column(JSONB, default=dict)
    resume_file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)