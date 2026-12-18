# Architecture

```mermaid
flowchart LR
    A[User speaks into microphone] --> B[Streamlit audio input]
    B --> C[Faster-Whisper STT]
    C --> D[Recognized text]
    D --> E[Ollama - Qwen2.5 3B]
    F[Conversation history] --> E
    E --> G[Generated answer]
    G --> H[Piper TTS]
    H --> I[WAV audio playback]
    G --> F
```

## Components

| Stage | Module | Technology | Notes |
|-------|--------|------------|-------|
| UI | `app.py` | Streamlit | Browser mic capture, chat history, latency log |
| STT | `voice_assistant/stt.py` | Faster-Whisper (`base`, CPU INT8) | Built-in VAD filter, automatic language detection |
| LLM | `voice_assistant/llm.py` | Ollama + `qwen2.5:3b` | History trimmed to last N messages to bound latency |
| TTS | `voice_assistant/tts.py` | Piper `en_US-lessac-medium` | Runs as a subprocess, outputs WAV |

## Design decisions

- **Everything local**: no hosted inference API is called at any stage.
- **CPU INT8 Whisper**: runs on any laptop without CUDA setup.
- **Small LLM (3B)**: best quality/latency trade-off on a CPU-only machine; swap via `OLLAMA_MODEL`.
- **Bounded history**: `MAX_HISTORY_MESSAGES` keeps prompt size (and latency) from growing forever.
- **Voice-friendly system prompt**: short sentences, no markdown, so TTS output sounds natural.
- **Modular package**: each stage is independent and can be benchmarked or replaced (`scripts/benchmark.py`).

## Known limitations / future work

- Processes one complete recorded utterance at a time (no live streaming).
- No barge-in / interruption handling.
- Piper's default voice is English only; Hindi speech input is handled by Whisper + Qwen, but spoken Hindi replies need a Hindi Piper voice.
- Possible upgrades: stream LLM tokens into sentence-level TTS, live VAD capture, GPU inference.
