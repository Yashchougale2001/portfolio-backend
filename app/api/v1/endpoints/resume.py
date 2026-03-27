from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.resume import ResumeData
from app.schemas.resume import ResumeDataResponse

router = APIRouter()


@router.get("", response_model=ResumeDataResponse)
async def get_resume(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ResumeData).where(ResumeData.is_active == True).limit(1)
    )
    resume = result.scalar_one_or_none()
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return ResumeDataResponse.model_validate(resume)