"""
utils/helpers.py — Shared utility functions used across the app.
No business logic here — pure helpers only.
"""

from __future__ import annotations

import re
import time
from datetime import datetime
from pathlib import Path


def format_timestamp(dt: datetime | None = None) -> str:
    """Return human-friendly timestamp like '2:34 PM'."""
    dt = dt or datetime.now()
    return dt.strftime("%-I:%M %p")


def sanitize_filename(name: str) -> str:
    """Remove characters unsafe for filenames."""
    return re.sub(r"[^\w\-_]", "_", name.strip())


def truncate_text(text: str, max_chars: int = 200) -> str:
    """Truncate text with ellipsis for display."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def count_words(text: str) -> int:
    """Count words in a string."""
    return len(text.split())


def simulated_typing_delay(text: str, base_ms: int = 800) -> float:
    """
    Return a realistic typing delay in seconds based on reply length.
    Shorter replies = shorter delay. Max ~2.5s.
    """
    words = count_words(text)
    delay = min(base_ms + (words * 30), 2500) / 1000.0
    return delay


def mask_api_key(key: str) -> str:
    """Return partially masked key for display: 'sk-ant-...xyz'."""
    if len(key) <= 8:
        return "****"
    return key[:6] + "..." + key[-4:]


def bytes_to_mb(size_bytes: int) -> float:
    """Convert bytes to MB."""
    return round(size_bytes / (1024 * 1024), 2)


def validate_file_size(size_bytes: int, max_mb: int = 10) -> tuple[bool, str]:
    """Return (ok, message) tuple."""
    mb = bytes_to_mb(size_bytes)
    if mb > max_mb:
        return False, f"File is {mb} MB — maximum allowed is {max_mb} MB."
    return True, f"{mb} MB"


def get_file_icon(filename: str) -> str:
    """Return an emoji icon for a file based on extension."""
    ext = Path(filename).suffix.lower()
    icons = {
        ".jpg": "🖼️",  ".jpeg": "🖼️",  ".png": "🖼️",
        ".txt": "📄",
        ".json": "📋",
        ".csv": "📊",
    }
    return icons.get(ext, "📁")
