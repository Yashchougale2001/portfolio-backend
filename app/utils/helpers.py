"""Misc helper utilities."""

from __future__ import annotations

import re
import math


def slugify(text: str) -> str:
    """Convert text to URL-safe slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")


def estimate_reading_time(content: str, wpm: int = 200) -> int:
    """Estimate reading time in minutes."""
    word_count = len(content.split())
    return max(1, math.ceil(word_count / wpm))