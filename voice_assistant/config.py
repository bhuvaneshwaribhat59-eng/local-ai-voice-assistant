"""Central configuration. Every value can be overridden with an environment variable."""
import os

LLM_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
WHISPER_SIZE = os.getenv("WHISPER_MODEL", "base")
PIPER_MODEL = os.getenv("PIPER_MODEL", "voices/en_US-lessac-medium.onnx")

# Keep only the last N chat messages (plus the system prompt) so prompt size,
# and therefore LLM latency, stays bounded in long conversations.
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "12"))

LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.5"))

SYSTEM_PROMPT = (
    "You are a helpful, friendly voice assistant. Give clear, concise answers "
    "that sound natural when spoken: short sentences, no markdown, no bullet "
    "points, no emojis. If the user asks a follow-up, use the conversation "
    "history. Reply in the language used by the user when possible."
)
