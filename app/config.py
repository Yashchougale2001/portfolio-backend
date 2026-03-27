"""Centralised application settings loaded from environment variables."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── App ──
    APP_NAME: str = "YashPortfolioAPI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me"
    API_V1_PREFIX: str = "/api/v1"

    # ── Database ──
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/portfolio_db"

    # ── JWT ──
    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # ── Admin seed ──
    ADMIN_EMAIL: str = "yash@yashchougale.dev"
    ADMIN_USERNAME: str = "yash"
    ADMIN_PASSWORD: str = "change-this"

    # ── GitHub ──
    GITHUB_USERNAME: str = ""
    GITHUB_TOKEN: str = ""

    # ── AI ──
    GROQ_API_KEY: str = ""
    LLM_MODEL_NAME: str = "llama-3.1-8b-instant"
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    CHROMA_PERSIST_DIR: str = "./chroma_data"

    # ── CORS ──
    CORS_ORIGINS: str = '["http://localhost:3000","http://localhost:5173"]'

    # ── Rate Limiting ──
    RATE_LIMIT: str = "60/minute"

    @property
    def cors_origins_list(self) -> List[str]:
        try:
            return json.loads(self.CORS_ORIGINS)
        except (json.JSONDecodeError, TypeError):
            return ["http://localhost:3000"]


settings = Settings()