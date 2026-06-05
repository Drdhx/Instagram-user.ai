"""
core/memory.py — Session memory (in-RAM) and long-term memory (persisted JSON).
Long-term memory extracts facts about the user from conversations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config import (
    LONG_TERM_MEMORY_FILE,
    MAX_CONVERSATION_HISTORY,
    MEMORY_EXTRACTION_PROMPT,
)


# ---------------------------------------------------------------------------
# Session memory (single conversation, lives in Streamlit session_state)
# ---------------------------------------------------------------------------

def trim_history(messages: list[dict]) -> list[dict]:
    """Keep only the last MAX_CONVERSATION_HISTORY messages."""
    return messages[-MAX_CONVERSATION_HISTORY:]


def format_history_for_llm(messages: list[dict]) -> list[dict]:
    """Return messages in the {"role": ..., "content": ...} format for LLM calls."""
    return [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if m.get("role") in ("user", "assistant")
    ]


# ---------------------------------------------------------------------------
# Long-term memory (persisted across sessions)
# ---------------------------------------------------------------------------

def load_long_term_memory() -> list[str]:
    """Load persisted long-term facts. Returns empty list if none."""
    path = Path(LONG_TERM_MEMORY_FILE)
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def save_long_term_memory(facts: list[str]) -> None:
    """Persist long-term facts to disk."""
    path = Path(LONG_TERM_MEMORY_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Deduplicate while preserving order
    seen: set[str] = set()
    unique = []
    for f in facts:
        if f not in seen:
            seen.add(f)
            unique.append(f)
    path.write_text(json.dumps(unique, ensure_ascii=False, indent=2), encoding="utf-8")


def extract_and_update_memory(
    messages: list[dict],
    api_key: str,
    existing_facts: list[str],
) -> list[str]:
    """
    Run LLM over the recent conversation to extract new user facts.
    Merges with existing facts and saves to disk.
    Returns updated facts list.
    """
    from core.llm_router import chat

    if not messages:
        return existing_facts

    # Build conversation text for extraction
    convo_text = "\n".join(
        f"{m['role'].capitalize()}: {m['content']}"
        for m in messages[-10:]  # only last 10 messages
    )

    prompt = MEMORY_EXTRACTION_PROMPT.format(conversation=convo_text)

    try:
        response = chat(
            api_key=api_key,
            system_prompt=(
                "You are a JSON-only responder. "
                "Return only a raw JSON list of strings. No markdown."
            ),
            messages=[{"role": "user", "content": prompt}],
            stream=False,
        )

        import re
        raw = re.sub(r"```(?:json)?", "", response).strip()
        new_facts: list[str] = json.loads(raw)

        if isinstance(new_facts, list):
            merged = existing_facts + [f for f in new_facts if f not in existing_facts]
            save_long_term_memory(merged)
            return merged

    except Exception:
        pass  # memory extraction is best-effort; never break chat

    return existing_facts


def clear_long_term_memory() -> None:
    """Wipe all persisted long-term memory."""
    path = Path(LONG_TERM_MEMORY_FILE)
    if path.exists():
        path.unlink()
