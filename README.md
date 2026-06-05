# 💬 Her — Persona Chatbot

An AI chatbot that learns your person's texting style from their chat screenshots or exported chat files and replies exactly like them. Built with Streamlit, featuring an Instagram-style dark UI.

---

## ✨ Features

- **Multi-provider LLM support** — works with Gemini, Grok, OpenAI, and Anthropic (auto-detected from your API key)
- **Smart file ingestion** — upload chat screenshots (JPG/PNG via OCR) or exported text files (.txt / .json)
- **Persona extraction** — LLM analyzes tone, vocabulary, emojis, reply length, language style, and mood patterns
- **Multi-language** — English, Tamil, Tanglish, or any mix (auto-detected)
- **Long-term memory** — remembers facts about you across conversations
- **Typing delay simulation** — realistic reply timing based on message length
- **Instagram-style dark UI** — gradient bubbles, animated typing indicator, sticky header
- **Modular production-grade code** — easy to extend with new providers or features

---

## 📁 Project Structure

```
gf_chatbot/
├── app.py                  # Streamlit entry point
├── config.py               # All constants, prompts, settings
├── requirements.txt
├── .gitignore
├── README.md
│
├── core/
│   ├── llm_router.py       # Auto-detect provider, unified chat interface
│   ├── extractor.py        # OCR + text file processing
│   ├── persona.py          # Persona build, save, load
│   └── memory.py           # Session + long-term memory
│
├── ui/
│   └── styles.py           # Instagram CSS, bubble renderers
│
├── utils/
│   └── helpers.py          # Shared utility functions
│
└── data/
    ├── uploads/            # Temp upload storage (gitignored)
    ├── personas/           # Saved persona JSON files (gitignored)
    └── memory/             # Long-term memory JSON (gitignored)
```

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/gf-chatbot.git
cd gf-chatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR (for image screenshots)

| OS | Command |
|----|---------|
| Ubuntu/Debian | `sudo apt install tesseract-ocr tesseract-ocr-tam` |
| macOS | `brew install tesseract` |
| Windows | Download from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki) |

> Tamil OCR support: `sudo apt install tesseract-ocr-tam` (Linux) or include `tam` lang pack on other OS.

### 5. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 🔑 Supported API Keys

| Provider | Key prefix | Get key |
|----------|-----------|---------|
| Google Gemini | `AIza...` | [aistudio.google.com](https://aistudio.google.com/app/apikey) |
| xAI Grok | `xai-...` | [console.x.ai](https://console.x.ai) |
| OpenAI | `sk-...` | [platform.openai.com](https://platform.openai.com/api-keys) |
| Anthropic | `sk-ant-...` | [console.anthropic.com](https://console.anthropic.com) |

The app **auto-detects** the provider from your key — no extra configuration needed.

---

## 📤 Uploading Chat Files

### Option A — Screenshots (JPG/PNG)
Export or screenshot your WhatsApp / Instagram / Telegram chat. Upload the images directly. OCR extracts the text automatically.

### Option B — Exported text files (.txt)
In WhatsApp: Chat → Export Chat → Without Media → share the `.txt` file.

### Option C — JSON
Export from tools that produce `{"messages": [...]}` format.

> **Tip**: Upload multiple files at once for a richer persona.

---

## 🛠 Adding a New LLM Provider

1. Add a new prefix entry in `config.py → API_KEY_PREFIX_MAP`
2. Add a default model in `config.py → DEFAULT_MODELS`
3. Add a `_chat_newprovider()` function in `core/llm_router.py`
4. Add the dispatch case in `core/llm_router.py → chat()`

That's it — no other files need to change.

---

## ⚙️ Configuration

All tuneable settings are in `config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `TYPING_DELAY_MS` | `800` | Base typing delay in ms |
| `MAX_CONVERSATION_HISTORY` | `20` | Messages kept in session |
| `OCR_LANGUAGES` | `eng+tam` | Tesseract language codes |
| `MAX_UPLOAD_SIZE_MB` | `10` | Max upload size |

---

## 🔒 Privacy

- Your API key is **never stored to disk** — it only lives in your browser session.
- Uploaded chat files are processed in memory and deleted after extraction.
- Persona files are stored **locally** in `data/personas/` — not sent anywhere.
- Long-term memory is stored **locally** in `data/memory/`.
- Chat messages are sent to your chosen LLM provider's API. Review their privacy policy accordingly.
- `data/` is in `.gitignore` — personal data will never be accidentally committed.

---

## 🧩 Roadmap / Easy Feature Additions

- [ ] Mood slider (manual mood input before chatting)
- [ ] Voice message support (Whisper transcription)
- [ ] Multiple persona switching mid-chat
- [ ] Export conversation history as PDF
- [ ] Docker deployment
- [ ] Telegram / WhatsApp bot integration

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

<p align="center">Built with ❤️ using Streamlit</p>
