"""
core/llm_router.py — Auto-detect LLM provider from API key and provide
a unified chat interface. Adding a new provider = add one entry here only.
"""

from __future__ import annotations

import re
from typing import Generator

from config import (
    API_KEY_PREFIX_MAP,
    DEFAULT_MODELS,
    PROVIDER_ANTHROPIC,
    PROVIDER_GEMINI,
    PROVIDER_GROK,
    PROVIDER_OPENAI,
)


# ---------------------------------------------------------------------------
# Provider detection
# ---------------------------------------------------------------------------

def detect_provider(api_key: str) -> str | None:
    """Return provider name from API key prefix, or None if unrecognised."""
    api_key = api_key.strip()
    # Check anthropic first because 'sk-ant' starts with 'sk-'
    for prefix, provider in sorted(API_KEY_PREFIX_MAP.items(), key=lambda x: -len(x[0])):
        if api_key.startswith(prefix):
            return provider
    return None


def validate_api_key(api_key: str) -> tuple[bool, str]:
    """Return (is_valid, message)."""
    if not api_key or len(api_key.strip()) < 10:
        return False, "API key is too short."
    provider = detect_provider(api_key.strip())
    if provider is None:
        return False, (
            "Could not detect provider. "
            "Supported prefixes: sk- (OpenAI), sk-ant (Anthropic), AIza (Gemini), xai- (Grok)."
        )
    return True, f"Detected provider: {provider.upper()}"


# ---------------------------------------------------------------------------
# Unified chat call
# ---------------------------------------------------------------------------

def chat(
    api_key: str,
    system_prompt: str,
    messages: list[dict],
    stream: bool = False,
) -> str | Generator[str, None, None]:
    """
    Unified chat interface across all providers.

    Args:
        api_key:       Raw API key string.
        system_prompt: Persona system prompt.
        messages:      List of {"role": "user"|"assistant", "content": "..."} dicts.
        stream:        If True, return a generator of string chunks.

    Returns:
        Full response string (stream=False) or generator of chunks (stream=True).
    """
    provider = detect_provider(api_key.strip())
    if provider is None:
        raise ValueError("Unrecognised API key prefix.")

    model = DEFAULT_MODELS[provider]

    if provider == PROVIDER_OPENAI:
        return _chat_openai(api_key, model, system_prompt, messages, stream)
    elif provider == PROVIDER_ANTHROPIC:
        return _chat_anthropic(api_key, model, system_prompt, messages, stream)
    elif provider == PROVIDER_GEMINI:
        return _chat_gemini(api_key, model, system_prompt, messages, stream)
    elif provider == PROVIDER_GROK:
        return _chat_grok(api_key, model, system_prompt, messages, stream)
    else:
        raise ValueError(f"Provider '{provider}' not implemented.")


# ---------------------------------------------------------------------------
# Provider implementations
# ---------------------------------------------------------------------------

def _chat_openai(api_key, model, system_prompt, messages, stream):
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    response = client.chat.completions.create(
        model=model,
        messages=full_messages,
        stream=stream,
    )
    if stream:
        def _gen():
            for chunk in response:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
        return _gen()
    return response.choices[0].message.content


def _chat_anthropic(api_key, model, system_prompt, messages, stream):
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    if stream:
        def _gen():
            with client.messages.stream(
                model=model,
                max_tokens=1024,
                system=system_prompt,
                messages=messages,
            ) as s:
                for text in s.text_stream:
                    yield text
        return _gen()
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=system_prompt,
        messages=messages,
    )
    return response.content[0].text


def _chat_gemini(api_key, model, system_prompt, messages, stream):
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    gemini_model = genai.GenerativeModel(
        model_name=model,
        system_instruction=system_prompt,
    )
    # Convert messages to Gemini format
    history = []
    for m in messages[:-1]:
        history.append({
            "role": "user" if m["role"] == "user" else "model",
            "parts": [m["content"]],
        })
    chat_session = gemini_model.start_chat(history=history)
    last_msg = messages[-1]["content"] if messages else ""

    if stream:
        response = chat_session.send_message(last_msg, stream=True)
        def _gen():
            for chunk in response:
                yield chunk.text
        return _gen()
    response = chat_session.send_message(last_msg)
    return response.text


def _chat_grok(api_key, model, system_prompt, messages, stream):
    """Grok uses an OpenAI-compatible endpoint."""
    from openai import OpenAI
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.x.ai/v1",
    )
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    response = client.chat.completions.create(
        model=model,
        messages=full_messages,
        stream=stream,
    )
    if stream:
        def _gen():
            for chunk in response:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
        return _gen()
    return response.choices[0].message.content
