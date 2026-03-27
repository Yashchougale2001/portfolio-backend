"""Re-export all models so Alembic can discover them."""

from app.models.base import Base
from app.models.user import User
from app.models.project import Project
from app.models.blog import BlogPost
from app.models.analytics import AnalyticsEvent
from app.models.chatbot import ChatbotDocument
from app.models.resume import ResumeData
from app.models.contact import ContactMessage

__all__ = [
    "Base",
    "User",
    "Project",
    "BlogPost",
    "AnalyticsEvent",
    "ChatbotDocument",
    "ResumeData",
    "ContactMessage",
]