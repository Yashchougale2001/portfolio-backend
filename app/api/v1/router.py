"""Aggregate all v1 endpoint routers."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    auth,
    projects,
    blogs,
    chatbot,
    github,
    analytics,
    resume,
    contact,
    terminal,
    admin,
)

api_v1_router = APIRouter()

api_v1_router.include_router(health.router, tags=["Health"])
api_v1_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_v1_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_v1_router.include_router(blogs.router, prefix="/blogs", tags=["Blog"])
api_v1_router.include_router(chatbot.router, prefix="/chatbot", tags=["AI Chatbot"])
api_v1_router.include_router(github.router, prefix="/github", tags=["GitHub"])
api_v1_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_v1_router.include_router(resume.router, prefix="/resume", tags=["Resume"])
api_v1_router.include_router(contact.router, prefix="/contact", tags=["Contact"])
api_v1_router.include_router(terminal.router, prefix="/terminal", tags=["Terminal"])
api_v1_router.include_router(admin.router, prefix="/admin", tags=["Admin"])