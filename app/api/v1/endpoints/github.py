from fastapi import APIRouter, HTTPException
from loguru import logger

from app.services import github_service
from app.config import settings

router = APIRouter()


@router.get("/stats")
async def github_stats():
    if not settings.GITHUB_USERNAME:
        raise HTTPException(status_code=503, detail="GitHub not configured")
    try:
        return await github_service.get_github_stats()
    except Exception as e:
        logger.error("GitHub stats error: {}", e)
        raise HTTPException(status_code=502, detail="Failed to fetch GitHub data")


@router.get("/repos")
async def github_repos():
    if not settings.GITHUB_USERNAME:
        raise HTTPException(status_code=503, detail="GitHub not configured")
    try:
        return await github_service.get_github_repos()
    except Exception as e:
        logger.error("GitHub repos error: {}", e)
        raise HTTPException(status_code=502, detail="Failed to fetch GitHub repos")