"""Chat with a local Ollama model."""
import json
import urllib.error
import urllib.request

from . import config


def ask_local_llm(messages):
    """Send the system prompt plus recent history and return the reply."""
    trimmed = messages[:1] + messages[1:][-config.MAX_HISTORY_MESSAGES:]
    body = {"model": config.LLM_MODEL, "messages": trimmed, "stream": False,
            "options": {"num_predict": 200}}
    request = urllib.request.Request(
        config.OLLAMA_URL + "/api/chat", data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            return json.load(response)["message"]["content"].strip()
    except urllib.error.URLError as error:
        raise RuntimeError(f"Ollama request failed ({error}). Is Ollama running and "
                           f"{config.LLM_MODEL} pulled?") from error
