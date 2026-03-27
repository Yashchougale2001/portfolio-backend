from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.contact import ContactMessage
from app.schemas.contact import ContactMessageCreate, ContactMessageResponse

router = APIRouter()


@router.post("", response_model=ContactMessageResponse, status_code=201)
async def send_message(body: ContactMessageCreate, db: AsyncSession = Depends(get_db)):
    msg = ContactMessage(**body.model_dump())
    db.add(msg)
    await db.flush()
    await db.refresh(msg)
    return ContactMessageResponse.model_validate(msg)