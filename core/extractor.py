"""
core/extractor.py — Extract raw chat text from uploaded files.
Supports images (OCR via pytesseract) and text/JSON files.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Union

from PIL import Image

from config import (
    OCR_LANGUAGES,
    SUPPORTED_IMAGE_EXTENSIONS,
    SUPPORTED_TEXT_EXTENSIONS,
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_chat_text(file_path: Union[str, Path]) -> str:
    """
    Extract raw chat text from a file.
    Dispatches to the correct handler based on file extension.

    Returns cleaned plain-text string of the conversation.
    Raises ValueError for unsupported file types.
    """
    path = Path(file_path)
    ext  = path.suffix.lower()

    if ext in SUPPORTED_IMAGE_EXTENSIONS:
        return _extract_from_image(path)
    elif ext in SUPPORTED_TEXT_EXTENSIONS:
        return _extract_from_text_file(path)
    else:
        raise ValueError(
            f"Unsupported file type: '{ext}'. "
            f"Supported: {SUPPORTED_IMAGE_EXTENSIONS | SUPPORTED_TEXT_EXTENSIONS}"
        )


def extract_from_bytes(file_bytes: bytes, filename: str) -> str:
    """
    Extract chat text directly from bytes (for Streamlit uploaded files).
    Writes to a temp file, processes, then cleans up.
    """
    import tempfile
    ext = Path(filename).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(file_bytes)
        tmp_path = Path(tmp.name)
    try:
        return extract_chat_text(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Image OCR
# ---------------------------------------------------------------------------

def _extract_from_image(path: Path) -> str:
    """
    Run Tesseract OCR on an image and return cleaned text.
    Handles WhatsApp / Instagram screenshot layouts.
    """
    try:
        import pytesseract
    except ImportError:
        raise ImportError(
            "pytesseract is not installed. Run: pip install pytesseract\n"
            "Also install Tesseract binary: https://github.com/tesseract-ocr/tesseract"
        )

    image = Image.open(path).convert("RGB")

    # Use page segmentation mode 6 (uniform block of text) for chat UIs
    custom_config = f"--oem 3 --psm 6 -l {OCR_LANGUAGES}"
    raw_text = pytesseract.image_to_string(image, config=custom_config)

    return _clean_ocr_output(raw_text)


def _clean_ocr_output(text: str) -> str:
    """Remove OCR noise, timestamps, status lines from chat screenshots."""
    lines = text.splitlines()
    cleaned = []

    # Patterns to skip (timestamps, delivery status, UI chrome)
    skip_patterns = [
        r"^\d{1,2}:\d{2}\s*(AM|PM)?$",           # pure timestamps
        r"^(Delivered|Read|Seen|Sent)$",           # WhatsApp status
        r"^\+?\d[\d\s\-]{8,}$",                   # phone numbers
        r"^(Today|Yesterday|\w+ \d{1,2}, \d{4})$",# date headers
        r"^(Messages|Chats|Search)$",              # UI labels
        r"^\.{3}$",                                # ellipsis artifacts
        r"^\s*$",                                  # blank lines
    ]
    skip_re = [re.compile(p, re.IGNORECASE) for p in skip_patterns]

    for line in lines:
        stripped = line.strip()
        if any(r.match(stripped) for r in skip_re):
            continue
        if len(stripped) < 2:
            continue
        cleaned.append(stripped)

    return "\n".join(cleaned)


# ---------------------------------------------------------------------------
# Text / JSON file processing
# ---------------------------------------------------------------------------

def _extract_from_text_file(path: Path) -> str:
    """Handle .txt, .json, .csv chat exports."""
    content = path.read_text(encoding="utf-8", errors="replace")

    if path.suffix.lower() == ".json":
        return _parse_json_chat(content)
    else:
        return _clean_text_chat(content)


def _parse_json_chat(content: str) -> str:
    """
    Parse common JSON chat export formats.
    Supports WhatsApp JSON, generic {"messages": [...]} structures.
    """
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        # If it's not valid JSON, treat as plain text
        return _clean_text_chat(content)

    lines = []

    # Format 1: {"messages": [{"from": "...", "text": "..."}]}
    if isinstance(data, dict) and "messages" in data:
        for msg in data["messages"]:
            sender = msg.get("from") or msg.get("sender") or msg.get("author") or "?"
            text   = msg.get("text") or msg.get("body") or msg.get("content") or ""
            if text and isinstance(text, str):
                lines.append(f"{sender}: {text}")

    # Format 2: flat list of message objects
    elif isinstance(data, list):
        for msg in data:
            if isinstance(msg, dict):
                sender = msg.get("from") or msg.get("sender") or "?"
                text   = msg.get("text") or msg.get("body") or ""
                if text:
                    lines.append(f"{sender}: {text}")

    return "\n".join(lines) if lines else _clean_text_chat(content)


def _clean_text_chat(content: str) -> str:
    """
    Clean a plain-text WhatsApp export.
    Format: [DD/MM/YYYY, HH:MM] Name: Message
    """
    lines = []
    for line in content.splitlines():
        # Strip leading timestamp if present: [12/01/2024, 10:30 AM]
        line = re.sub(r"^\[?[\d/\-]+,?\s*\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?\]?\s*", "", line)
        line = line.strip()
        if len(line) > 2:
            lines.append(line)
    return "\n".join(lines)
