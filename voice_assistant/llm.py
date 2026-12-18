"""Local LLM inference through Ollama."""
from . import config


def trim_history(messages: list[dict], max_messages: int | None = None) -> list[dict]:
    """Keep the system prompt plus the most recent `max_messages` messages."""
    limit = config.MAX_HISTORY_MESSAGES if max_messages is None else max_messages
    if not messages:
        return messages
    system, rest = messages[:1], messages[1:]
    if messages[0].get("role") != "system":
        system, rest = [], messages
    return system + rest[-limit:] if limit > 0 else system


def ask_local_llm(messages: list[dict]) -> str:
    import ollama

    response = ollama.chat(
        model=config.LLM_MODEL,
        messages=trim_history(messages),
        options={"temperature": config.LLM_TEMPERATURE},
    )
    return response["message"]["content"].strip()
