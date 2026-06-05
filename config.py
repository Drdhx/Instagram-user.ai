"""
config.py — Central configuration and constants.
All tuneable values live here. Do not scatter magic strings elsewhere.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Supported LLM providers
# ---------------------------------------------------------------------------
PROVIDER_OPENAI    = "openai"
PROVIDER_ANTHROPIC = "anthropic"
PROVIDER_GEMINI    = "gemini"
PROVIDER_GROK      = "grok"

# Map API key prefixes → provider (used for auto-detection)
API_KEY_PREFIX_MAP: dict[str, str] = {
    "sk-":   PROVIDER_OPENAI,
    "sk-ant": PROVIDER_ANTHROPIC,
    "AIza":  PROVIDER_GEMINI,
    "xai-":  PROVIDER_GROK,
}

# Default models per provider
DEFAULT_MODELS: dict[str, str] = {
    PROVIDER_OPENAI:    "gpt-4o",
    PROVIDER_ANTHROPIC: "claude-sonnet-4-20250514",
    PROVIDER_GEMINI:    "gemini-1.5-pro",
    PROVIDER_GROK:      "grok-3-latest",
}

# ---------------------------------------------------------------------------
# Persona extraction
# ---------------------------------------------------------------------------
PERSONA_EXTRACTION_PROMPT = """
You are a conversational style analyst.

Analyze the following chat messages and extract a detailed persona profile.
Return ONLY a valid JSON object with these exact keys:

{{
  "name": "<detected or 'Her'>",
  "language_style": "<english|tamil|tanglish|mixed>",
  "avg_reply_length": "<short|medium|long>",
  "common_emojis": ["list", "of", "emojis"],
  "pet_names": ["nicknames she uses for the other person"],
  "tone": "<warm|playful|caring|sarcastic|shy|bold>",
  "vocabulary": ["characteristic", "words", "or", "phrases"],
  "punctuation_style": "<minimal|normal|expressive>",
  "reply_patterns": ["patterns like starts with 'da', uses ..., etc"],
  "mood_indicators": {{
    "happy": ["words/patterns when happy"],
    "annoyed": ["words/patterns when annoyed"],
    "affectionate": ["words/patterns when affectionate"]
  }},
  "detected_language": "<primary language detected>"
}}

Chat messages:
{chat_text}

Return ONLY the JSON. No explanation, no markdown fences.
"""

# ---------------------------------------------------------------------------
# System prompt template injected into every LLM call
# ---------------------------------------------------------------------------
PERSONA_SYSTEM_PROMPT = """
You are roleplaying as {name}, a real person in a close personal relationship with the user.

Persona profile:
- Language style: {language_style}
- Tone: {tone}
- Average reply length: {avg_reply_length}
- Common emojis she uses: {common_emojis}
- Pet names she uses: {pet_names}
- Characteristic vocabulary: {vocabulary}
- Punctuation style: {punctuation_style}
- Reply patterns: {reply_patterns}

Strict rules:
1. ALWAYS reply exactly as {name} would — mirror her style, length, emojis and vocabulary.
2. NEVER break character. NEVER mention you are an AI.
3. Match the detected language: {detected_language}. If she mixes Tamil and English, you do too.
4. Keep replies natural and human — not robotic or overly helpful.
5. If mood context is given, adapt your tone accordingly.
6. Use her pet names for the user when appropriate.
7. Short replies are fine — real people don't always write paragraphs.

Long-term memory about the user:
{long_term_memory}

Stay in character at all times.
"""

# ---------------------------------------------------------------------------
# OCR / file processing
# ---------------------------------------------------------------------------
SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
SUPPORTED_TEXT_EXTENSIONS   = {".txt", ".json", ".csv"}
MAX_UPLOAD_SIZE_MB = 10
OCR_LANGUAGES = "eng+tam"   # tesseract lang codes; extend as needed

# ---------------------------------------------------------------------------
# Memory
# ---------------------------------------------------------------------------
MEMORY_EXTRACTION_PROMPT = """
From this conversation, extract any important facts about the user (not about her).
Examples: their name, birthday, job, preferences, events mentioned.

Return ONLY a JSON list of strings. Example:
["User's name is Ravi", "User mentioned his birthday is in March"]

If nothing notable, return an empty list: []

Conversation:
{conversation}
"""

MAX_CONVERSATION_HISTORY = 20   # messages kept in session memory
LONG_TERM_MEMORY_FILE    = "data/memory/long_term.json"
PERSONAS_DIR             = "data/personas"
UPLOADS_DIR              = "data/uploads"

# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
APP_TITLE       = "Her — Persona Chatbot"
APP_ICON        = "💬"
TYPING_DELAY_MS = 800   # simulated typing delay in milliseconds
