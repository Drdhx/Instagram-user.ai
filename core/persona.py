"""
core/persona.py — Build, save, load and manage persona profiles.
A persona is a JSON object describing her communication style.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from config import (
    PERSONA_EXTRACTION_PROMPT,
    PERSONA_SYSTEM_PROMPT,
    PERSONAS_DIR,
)


# ---------------------------------------------------------------------------
# Persona extraction
# ---------------------------------------------------------------------------

def build_persona(chat_text: str, api_key: str) -> dict[str, Any]:
    """
    Analyse raw chat text and return a persona dict.
    Uses the configured LLM to extract style patterns.
    """
    from core.llm_router import chat, detect_provider

    prompt = PERSONA_EXTRACTION_PROMPT.format(chat_text=chat_text[:8000])

    # Use a simple user message — no persona system prompt here
    response = chat(
        api_key=api_key,
        system_prompt=(
            "You are a JSON-only responder. "
            "Return only raw valid JSON. No markdown, no explanation."
        ),
        messages=[{"role": "user", "content": prompt}],
        stream=False,
    )

    return _parse_persona_json(response)


def _parse_persona_json(raw: str) -> dict[str, Any]:
    """Safely parse the LLM JSON response into a persona dict."""
    # Strip markdown fences if present
    raw = re.sub(r"```(?:json)?", "", raw).strip()

    try:
        persona = json.loads(raw)
    except json.JSONDecodeError:
        # Attempt partial extraction with regex as fallback
        persona = _fallback_persona()

    return _validate_and_fill_defaults(persona)


def _validate_and_fill_defaults(persona: dict) -> dict:
    """Ensure all required keys exist with sensible defaults."""
    defaults = {
        "name":              "Her",
        "language_style":    "mixed",
        "avg_reply_length":  "short",
        "common_emojis":     ["❤️", "😊"],
        "pet_names":         [],
        "tone":              "warm",
        "vocabulary":        [],
        "punctuation_style": "normal",
        "reply_patterns":    [],
        "mood_indicators":   {"happy": [], "annoyed": [], "affectionate": []},
        "detected_language": "english",
    }
    for key, default in defaults.items():
        if key not in persona or persona[key] is None:
            persona[key] = default
    return persona


def _fallback_persona() -> dict:
    """Return a safe default persona when JSON parsing fails completely."""
    return {
        "name":              "Her",
        "language_style":    "mixed",
        "avg_reply_length":  "short",
        "common_emojis":     ["😊", "❤️"],
        "pet_names":         [],
        "tone":              "warm",
        "vocabulary":        [],
        "punctuation_style": "normal",
        "reply_patterns":    [],
        "mood_indicators":   {"happy": [], "annoyed": [], "affectionate": []},
        "detected_language": "auto",
    }


# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------

def build_system_prompt(persona: dict, long_term_memory: list[str]) -> str:
    """Render the persona system prompt string from a persona dict."""
    memory_text = (
        "\n".join(f"- {fact}" for fact in long_term_memory)
        if long_term_memory
        else "No long-term memory yet."
    )

    return PERSONA_SYSTEM_PROMPT.format(
        name              = persona.get("name", "Her"),
        language_style    = persona.get("language_style", "mixed"),
        tone              = persona.get("tone", "warm"),
        avg_reply_length  = persona.get("avg_reply_length", "short"),
        common_emojis     = ", ".join(persona.get("common_emojis", [])),
        pet_names         = ", ".join(persona.get("pet_names", [])) or "none detected",
        vocabulary        = ", ".join(persona.get("vocabulary", [])) or "none detected",
        punctuation_style = persona.get("punctuation_style", "normal"),
        reply_patterns    = "; ".join(persona.get("reply_patterns", [])) or "none detected",
        detected_language = persona.get("detected_language", "auto"),
        long_term_memory  = memory_text,
    )


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def save_persona(persona: dict, name: str = "default") -> Path:
    """Save persona to JSON file. Returns the saved path."""
    personas_dir = Path(PERSONAS_DIR)
    personas_dir.mkdir(parents=True, exist_ok=True)
    path = personas_dir / f"{name}.json"
    path.write_text(json.dumps(persona, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_persona(name: str = "default") -> dict | None:
    """Load a saved persona. Returns None if not found."""
    path = Path(PERSONAS_DIR) / f"{name}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def list_personas() -> list[str]:
    """Return list of saved persona names (without extension)."""
    personas_dir = Path(PERSONAS_DIR)
    if not personas_dir.exists():
        return []
    return [p.stem for p in personas_dir.glob("*.json")]
