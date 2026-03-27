"""Fetch and cache GitHub profile data."""

from __future__ import annotations

from typing import Any

import httpx
from loguru import logger

from app.config import settings
from app.services.cache_service import cache

GITHUB_API = "https://api.github.com"
CACHE_TTL = 3600  # 1 hour


def _headers() -> dict:
    h = {"Accept": "application/vnd.github.v3+json"}
    if settings.GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
    return h


async def get_github_profile() -> dict[str, Any]:
    """Fetch GitHub user profile."""
    cached = cache.get("github:profile")
    if cached:
        return cached

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{GITHUB_API}/users/{settings.GITHUB_USERNAME}",
            headers=_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

    profile = {
        "username": data.get("login"),
        "name": data.get("name"),
        "bio": data.get("bio"),
        "avatar_url": data.get("avatar_url"),
        "public_repos": data.get("public_repos"),
        "followers": data.get("followers"),
        "following": data.get("following"),
        "html_url": data.get("html_url"),
        "created_at": data.get("created_at"),
    }
    cache.set("github:profile", profile, CACHE_TTL)
    return profile


async def get_github_repos() -> list[dict[str, Any]]:
    """Fetch public repositories sorted by recent update."""
    cached = cache.get("github:repos")
    if cached:
        return cached

    repos = []
    page = 1
    async with httpx.AsyncClient() as client:
        while True:
            resp = await client.get(
                f"{GITHUB_API}/users/{settings.GITHUB_USERNAME}/repos",
                headers=_headers(),
                params={"sort": "updated", "per_page": 100, "page": page},
                timeout=10,
            )
            resp.raise_for_status()
            batch = resp.json()
            if not batch:
                break
            repos.extend(batch)
            page += 1
            if len(batch) < 100:
                break

    cleaned = [
        {
            "name": r["name"],
            "description": r.get("description"),
            "html_url": r["html_url"],
            "language": r.get("language"),
            "stargazers_count": r.get("stargazers_count", 0),
            "forks_count": r.get("forks_count", 0),
            "updated_at": r.get("updated_at"),
            "topics": r.get("topics", []),
        }
        for r in repos
        if not r.get("fork")
    ]
    cache.set("github:repos", cleaned, CACHE_TTL)
    return cleaned


async def get_github_stats() -> dict[str, Any]:
    """Aggregate language statistics and activity overview."""
    cached = cache.get("github:stats")
    if cached:
        return cached

    profile = await get_github_profile()
    repos = await get_github_repos()

    language_counts: dict[str, int] = {}
    total_stars = 0
    total_forks = 0

    for repo in repos:
        lang = repo.get("language")
        if lang:
            language_counts[lang] = language_counts.get(lang, 0) + 1
        total_stars += repo.get("stargazers_count", 0)
        total_forks += repo.get("forks_count", 0)

    stats = {
        "profile": profile,
        "total_repos": len(repos),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "languages": language_counts,
        "top_repos": sorted(repos, key=lambda r: r["stargazers_count"], reverse=True)[:5],
        "recent_repos": repos[:5],
    }
    cache.set("github:stats", stats, CACHE_TTL)
    return stats