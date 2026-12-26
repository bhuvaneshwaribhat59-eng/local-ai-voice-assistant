"""Settings. Each can be overridden with an environment variable."""
import os
from pathlib import Path

VOICES = Path(__file__).resolve().parent.parent / "voices"
LLM_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
WHISPER_SIZE = os.getenv("WHISPER_SIZE", "base")
PIPER_MODEL = os.getenv("PIPER_MODEL", str(VOICES / "en_US-lessac-medium.onnx"))
PIPER_HINDI_MODEL = os.getenv("PIPER_HINDI_MODEL", str(VOICES / "hi_IN-pratham-medium.onnx"))
MAX_HISTORY_MESSAGES = 12
SYSTEM_PROMPT = (
    "You are a friendly voice assistant. Reply in the user's language (English or Hindi; "
    "write Hindi in Devanagari). Use one to three short sentences. No markdown, lists or emojis."
)
