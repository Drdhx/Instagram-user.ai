"""
ui/styles.py — Instagram-style chat CSS injected into Streamlit.
All visual theming lives here. Change fonts/colors here only.
"""

INSTAGRAM_CHAT_CSS = """
<style>
/* ── Base resets ── */
#MainMenu, footer, header { visibility: hidden; }

[data-testid="stAppViewContainer"] {
    background: #000000;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

[data-testid="stSidebar"] {
    background: #0a0a0a !important;
    border-right: 1px solid #262626 !important;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

/* ── Chat container ── */
.chat-wrapper {
    max-width: 480px;
    margin: 0 auto;
    padding: 12px 16px;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

/* ── Message bubbles ── */
.msg-row {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    margin-bottom: 2px;
}

.msg-row.user {
    flex-direction: row-reverse;
}

.bubble {
    max-width: 70%;
    padding: 10px 14px;
    border-radius: 22px;
    font-size: 14px;
    line-height: 1.45;
    word-break: break-word;
    position: relative;
}

/* Her messages (left) */
.bubble.her {
    background: #262626;
    color: #ffffff;
    border-bottom-left-radius: 4px;
}

/* User messages (right) */
.bubble.user {
    background: linear-gradient(135deg, #833ab4, #fd1d1d, #fcb045);
    color: #ffffff;
    border-bottom-right-radius: 4px;
}

/* ── Avatar ── */
.avatar {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: linear-gradient(135deg, #833ab4, #fd1d1d, #fcb045);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    flex-shrink: 0;
    color: white;
    font-weight: 600;
}

/* ── Timestamp ── */
.ts-label {
    font-size: 11px;
    color: #555555;
    text-align: center;
    margin: 8px 0 4px;
}

/* ── Typing indicator ── */
.typing-indicator {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 0;
}

.typing-dots {
    display: flex;
    gap: 4px;
    background: #262626;
    padding: 10px 16px;
    border-radius: 22px;
    border-bottom-left-radius: 4px;
}

.typing-dots span {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #888888;
    animation: bounce 1.2s infinite;
}

.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.6; }
    30% { transform: translateY(-5px); opacity: 1; }
}

/* ── Top header bar ── */
.chat-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    border-bottom: 1px solid #262626;
    max-width: 480px;
    margin: 0 auto;
    background: #000000;
    position: sticky;
    top: 0;
    z-index: 10;
}

.header-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: linear-gradient(135deg, #833ab4, #fd1d1d, #fcb045);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    color: white;
    font-weight: 700;
    flex-shrink: 0;
    border: 2px solid transparent;
    outline: 2px solid #833ab4;
    outline-offset: 2px;
}

.header-info h3 {
    margin: 0;
    font-size: 14px;
    font-weight: 600;
    color: #ffffff;
}

.header-info p {
    margin: 0;
    font-size: 12px;
    color: #00c853;
}

/* ── Input box ── */
.stTextInput input {
    background: #1a1a1a !important;
    border: 1px solid #363636 !important;
    border-radius: 24px !important;
    color: #ffffff !important;
    padding: 10px 18px !important;
    font-size: 14px !important;
}

.stTextInput input::placeholder {
    color: #555555 !important;
}

.stTextInput input:focus {
    border-color: #833ab4 !important;
    box-shadow: 0 0 0 2px rgba(131, 58, 180, 0.25) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #833ab4, #fd1d1d, #fcb045) !important;
    color: white !important;
    border: none !important;
    border-radius: 24px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 8px 20px !important;
    transition: opacity 0.2s !important;
}

.stButton > button:hover {
    opacity: 0.85 !important;
}

/* ── API key input field ── */
.api-key-card {
    background: #0a0a0a;
    border: 1px solid #262626;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 16px;
}

.api-key-card h4 {
    color: #ffffff;
    margin: 0 0 4px 0;
    font-size: 14px;
    font-weight: 600;
}

.api-key-card p {
    color: #888888;
    margin: 0 0 12px 0;
    font-size: 12px;
}

/* ── Persona card ── */
.persona-card {
    background: #0a0a0a;
    border: 1px solid #262626;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}

.persona-card h4 {
    color: #ffffff;
    margin: 0 0 8px 0;
    font-size: 13px;
    font-weight: 600;
}

.persona-tag {
    display: inline-block;
    background: #1a1a1a;
    border: 1px solid #363636;
    color: #cccccc;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 12px;
    margin: 2px 3px 2px 0;
}

/* ── Scrollable chat area ── */
.chat-scroll-area {
    max-height: 60vh;
    overflow-y: auto;
    scrollbar-width: thin;
    scrollbar-color: #333 transparent;
}

/* ── Status pill ── */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #0a2a0a;
    border: 1px solid #1a4a1a;
    color: #00c853;
    font-size: 11px;
    padding: 4px 10px;
    border-radius: 12px;
}

.status-pill.error {
    background: #2a0a0a;
    border-color: #4a1a1a;
    color: #ff5252;
}

.status-pill.warning {
    background: #2a2a0a;
    border-color: #4a3a0a;
    color: #ffb300;
}

/* ── Section dividers in sidebar ── */
hr.sidebar-divider {
    border: none;
    border-top: 1px solid #262626;
    margin: 16px 0;
}

/* ── Streamlit markdown override for dark ── */
.stMarkdown p, .stMarkdown li, .stMarkdown span {
    color: #cccccc !important;
}

/* ── Upload area ── */
[data-testid="stFileUploader"] {
    background: #0a0a0a !important;
    border: 1px dashed #363636 !important;
    border-radius: 12px !important;
}
</style>
"""


def render_message_bubble(role: str, content: str, persona_name: str = "Her") -> str:
    """Return HTML string for a single chat bubble."""
    if role == "assistant":
        initial = persona_name[0].upper() if persona_name else "H"
        return f"""
<div class="msg-row her">
    <div class="avatar">{initial}</div>
    <div class="bubble her">{content}</div>
</div>
"""
    else:
        return f"""
<div class="msg-row user">
    <div class="avatar" style="background:#333">U</div>
    <div class="bubble user">{content}</div>
</div>
"""


def render_typing_indicator(persona_name: str = "Her") -> str:
    """Return HTML for the animated typing indicator."""
    initial = persona_name[0].upper() if persona_name else "H"
    return f"""
<div class="typing-indicator">
    <div class="avatar">{initial}</div>
    <div class="typing-dots">
        <span></span><span></span><span></span>
    </div>
</div>
"""


def render_chat_header(persona_name: str, status: str = "Active now") -> str:
    """Return HTML for the sticky chat header."""
    initial = persona_name[0].upper() if persona_name else "H"
    return f"""
<div class="chat-header">
    <div class="header-avatar">{initial}</div>
    <div class="header-info">
        <h3>{persona_name}</h3>
        <p>● {status}</p>
    </div>
</div>
"""


def render_persona_tags(persona: dict) -> str:
    """Render persona traits as tags inside a card."""
    tags_html = ""
    for emoji in (persona.get("common_emojis") or [])[:5]:
        tags_html += f'<span class="persona-tag">{emoji}</span>'
    for word in (persona.get("vocabulary") or [])[:6]:
        tags_html += f'<span class="persona-tag">{word}</span>'
    tone = persona.get("tone", "")
    lang = persona.get("detected_language", "")
    if tone:
        tags_html += f'<span class="persona-tag">tone: {tone}</span>'
    if lang:
        tags_html += f'<span class="persona-tag">{lang}</span>'

    return f"""
<div class="persona-card">
    <h4>✨ {persona.get('name', 'Her')} — detected style</h4>
    {tags_html}
</div>
"""
