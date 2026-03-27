from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ResumeDataResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    title: str
    summary: str
    experience: list[dict]
    education: list[dict]
    skills: dict
    certifications: list[dict]
    contact_info: dict
    resume_file_url: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeDataUpdate(BaseModel):
    full_name: Optional[str] = None
    title: Optional[str] = None
    summary: Optional[str] = None
    experience: Optional[list[dict]] = None
    education: Optional[list[dict]] = None
    skills: Optional[dict] = None
    certifications: Optional[list[dict]] = None
    contact_info: Optional[dict] = None
    resume_file_url: Optional[str] = None