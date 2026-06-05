"""
app.py — Main Streamlit entry point.
Run with: streamlit run app.py

Architecture:
    Sidebar  → API key setup, file upload, persona management
    Main     → Instagram-style chat interface
"""

from __future__ import annotations

import time
from datetime import datetime

import streamlit as st

from config import APP_ICON, APP_TITLE, TYPING_DELAY_MS
from core.extractor import extract_from_bytes
from core.llm_router import detect_provider, validate_api_key
from core.memory import (
    extract_and_update_memory,
    format_history_for_llm,
    load_long_term_memory,
    trim_history,
    clear_long_term_memory,
)
from core.persona import (
    build_persona,
    build_system_prompt,
    list_personas,
    load_persona,
    save_persona,
)
from ui.styles import (
    INSTAGRAM_CHAT_CSS,
    render_chat_header,
    render_message_bubble,
    render_persona_tags,
    render_typing_indicator,
)
from utils.helpers import (
    format_timestamp,
    simulated_typing_delay,
    validate_file_size,
    get_file_icon,
)


# ── Page config (must be first Streamlit call) ──────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(INSTAGRAM_CHAT_CSS, unsafe_allow_html=True)


# ── Session state defaults ──────────────────────────────────────────────────
def _init_session():
    defaults = {
        "api_key":          "",
        "provider":         None,
        "persona":          None,
        "persona_name":     "default",
        "messages":         [],
        "long_term_memory": [],
        "chat_active":      False,
        "api_validated":    False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


# ═══════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS (defined before use)
# ═══════════════════════════════════════════════════════════════════════════

def _build_persona_flow(uploaded_files):
    """Extract text from uploads → build persona → save → activate chat."""
    with st.spinner("Reading your files…"):
        all_text_parts = []
        errors = []

        for f in uploaded_files:
            try:
                text = extract_from_bytes(f.read(), f.name)
                if text.strip():
                    all_text_parts.append(text)
            except Exception as e:
                errors.append(f"{f.name}: {e}")

        for err in errors:
            st.warning(f"⚠️ {err}")

        if not all_text_parts:
            st.error("Could not extract any text. Try a cleaner screenshot or .txt file.")
            return

        combined_text = "\n\n".join(all_text_parts)

    with st.spinner("Analysing her chat style…"):
        try:
            persona = build_persona(combined_text, st.session_state.api_key)
        except Exception as e:
            st.error(f"Persona build failed: {e}")
            return

    name = st.session_state.persona_name
    save_persona(persona, name)
    st.session_state.persona          = persona
    st.session_state.persona_name     = name
    st.session_state.long_term_memory = load_long_term_memory()
    st.session_state.chat_active      = True
    st.session_state.messages         = []
    st.success(f"✨ Persona '{name}' built! Start chatting.")
    st.rerun()


def _handle_user_message(text: str):
    """Append user message, get bot reply, update memory."""
    ts = format_timestamp()
    st.session_state.messages.append({"role": "user", "content": text, "ts": ts})

    system_prompt = build_system_prompt(
        st.session_state.persona,
        st.session_state.long_term_memory,
    )

    trimmed     = trim_history(st.session_state.messages)
    llm_messages = format_history_for_llm(trimmed)

    persona_name = st.session_state.persona.get("name", "Her")
    typing_placeholder = st.empty()
    typing_placeholder.markdown(
        f'<div class="chat-wrapper">{render_typing_indicator(persona_name)}</div>',
        unsafe_allow_html=True,
    )

    try:
        from core.llm_router import chat as llm_chat
        reply = llm_chat(
            api_key=st.session_state.api_key,
            system_prompt=system_prompt,
            messages=llm_messages,
            stream=False,
        )
    except Exception as e:
        typing_placeholder.empty()
        st.error(f"Reply failed: {e}")
        return

    delay = simulated_typing_delay(reply, base_ms=TYPING_DELAY_MS)
    time.sleep(delay)
    typing_placeholder.empty()

    st.session_state.messages.append({
        "role":    "assistant",
        "content": reply,
        "ts":      format_timestamp(),
    })

    # Update long-term memory every 5 user messages
    user_msg_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
    if user_msg_count % 5 == 0:
        st.session_state.long_term_memory = extract_and_update_memory(
            st.session_state.messages,
            st.session_state.api_key,
            st.session_state.long_term_memory,
        )

    st.rerun()


def _render_welcome():
    """Show the onboarding screen when no persona is active."""
    st.markdown("""
<div style='max-width:400px;margin:80px auto;text-align:center'>
    <div style='font-size:56px;margin-bottom:16px'>💬</div>
    <h2 style='color:#ffffff;font-size:22px;font-weight:600;margin-bottom:8px'>Her — Persona Chatbot</h2>
    <p style='color:#888888;font-size:14px;line-height:1.6;margin-bottom:32px'>
        Upload her chat screenshots or exported text files.<br>
        The AI will learn her style and reply just like her.
    </p>
    <div style='background:#0a0a0a;border:1px solid #262626;border-radius:16px;padding:20px;text-align:left'>
        <div style='color:#cccccc;font-size:13px;line-height:2'>
            <div>① Enter your API key in the sidebar</div>
            <div>② Upload chat screenshots or .txt files</div>
            <div>③ Click <strong style='color:#ffffff'>Build Persona</strong></div>
            <div>④ Start chatting 💕</div>
        </div>
    </div>
    <p style='color:#555555;font-size:11px;margin-top:24px'>
        Supports Gemini · Grok · OpenAI · Anthropic
    </p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
# APP ENTRY
# ═══════════════════════════════════════════════════════════════════════════

_init_session()


# ── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💬 Her — Setup")
    st.markdown("<hr class='sidebar-divider'>", unsafe_allow_html=True)

    # 1. API Key
    st.markdown("### 🔑 API Key")
    st.markdown(
        "<small style='color:#888'>Gemini (AIza...), Grok (xai-...), "
        "OpenAI (sk-...), Anthropic (sk-ant...)</small>",
        unsafe_allow_html=True,
    )

    api_input = st.text_input(
        "Enter your API key",
        type="password",
        value=st.session_state.api_key,
        placeholder="Paste your API key here...",
        label_visibility="collapsed",
    )

    if api_input != st.session_state.api_key:
        st.session_state.api_key      = api_input
        st.session_state.api_validated = False
        st.session_state.provider     = None

    if st.session_state.api_key:
        ok, msg = validate_api_key(st.session_state.api_key)
        if ok:
            st.session_state.provider      = detect_provider(st.session_state.api_key)
            st.session_state.api_validated = True
            st.markdown(f"<div class='status-pill'>✓ {msg}</div>", unsafe_allow_html=True)
        else:
            st.session_state.api_validated = False
            st.markdown(f"<div class='status-pill error'>✗ {msg}</div>", unsafe_allow_html=True)

    st.markdown("<hr class='sidebar-divider'>", unsafe_allow_html=True)

    # 2. Upload & Build Persona
    st.markdown("### 📁 Upload Chat")
    st.markdown(
        "<small style='color:#888'>Screenshots (JPG/PNG) or exported chat (.txt / .json)</small>",
        unsafe_allow_html=True,
    )

    uploaded_files = st.file_uploader(
        "Upload",
        type=["jpg", "jpeg", "png", "txt", "json"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded_files:
        total_size = sum(f.size for f in uploaded_files)
        size_ok, size_msg = validate_file_size(total_size)
        if not size_ok:
            st.error(size_msg)
        else:
            file_list_html = "".join(
                f"<div style='font-size:12px;color:#888;padding:2px 0'>"
                f"{get_file_icon(f.name)} {f.name}</div>"
                for f in uploaded_files
            )
            st.markdown(file_list_html, unsafe_allow_html=True)

    persona_name_input = st.text_input(
        "Persona name",
        value=st.session_state.persona_name,
        placeholder="e.g. priya, babe, default...",
    )
    st.session_state.persona_name = persona_name_input.strip() or "default"

    build_disabled = not (uploaded_files and st.session_state.api_validated)
    if st.button("✨ Build Persona", disabled=build_disabled, use_container_width=True):
        _build_persona_flow(uploaded_files)

    # 3. Load existing persona
    saved = list_personas()
    if saved:
        st.markdown("<hr class='sidebar-divider'>", unsafe_allow_html=True)
        st.markdown("### 📂 Saved Personas")
        selected = st.selectbox("Load", options=saved, label_visibility="collapsed")
        if st.button("Load persona", use_container_width=True):
            persona = load_persona(selected)
            if persona:
                st.session_state.persona          = persona
                st.session_state.persona_name     = selected
                st.session_state.long_term_memory = load_long_term_memory()
                st.session_state.chat_active      = True
                st.session_state.messages         = []
                st.success(f"Loaded '{selected}' persona!")
                st.rerun()

    # 4. Memory management
    if st.session_state.long_term_memory:
        st.markdown("<hr class='sidebar-divider'>", unsafe_allow_html=True)
        st.markdown("### 🧠 Memory")
        st.markdown(
            f"<small style='color:#888'>{len(st.session_state.long_term_memory)} facts stored</small>",
            unsafe_allow_html=True,
        )
        with st.expander("View memory", expanded=False):
            for fact in st.session_state.long_term_memory:
                st.markdown(f"<small style='color:#aaa'>• {fact}</small>", unsafe_allow_html=True)
        if st.button("🗑 Clear memory", use_container_width=True):
            clear_long_term_memory()
            st.session_state.long_term_memory = []
            st.success("Memory cleared.")

    # 5. Reset chat
    if st.session_state.messages:
        st.markdown("<hr class='sidebar-divider'>", unsafe_allow_html=True)
        if st.button("🔄 New conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


# ── MAIN CHAT AREA ──────────────────────────────────────────────────────────
if st.session_state.chat_active and st.session_state.persona:
    persona_name = st.session_state.persona.get("name", "Her")
    st.markdown(render_chat_header(persona_name), unsafe_allow_html=True)

    # Persona style card before first message
    if not st.session_state.messages:
        st.markdown(render_persona_tags(st.session_state.persona), unsafe_allow_html=True)

    # Render message history
    chat_html = '<div class="chat-wrapper">'
    for msg in st.session_state.messages:
        chat_html += render_message_bubble(msg["role"], msg["content"], persona_name)
    chat_html += "</div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    # Input bar
    col_input, col_send = st.columns([5, 1])
    with col_input:
        user_input = st.text_input(
            "Message",
            key="chat_input",
            placeholder=f"Message {persona_name}...",
            label_visibility="collapsed",
        )
    with col_send:
        send_clicked = st.button("➤", use_container_width=True)

    if (send_clicked or user_input) and user_input.strip():
        _handle_user_message(user_input.strip())

else:
    _render_welcome()
