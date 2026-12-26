# Architecture

STT → LLM → TTS, repeated for each turn.

```mermaid
flowchart LR
    A[Microphone] --> V[Voice activity detection]
    V --> C[Faster-Whisper STT]
    C --> E[Ollama Qwen2.5 3B]
    F[Conversation history] --> E
    E --> F
    E --> H[Piper TTS]
    H --> I[Audio playback]
    I -->|listen again| A
```

- All models run locally; Whisper uses CPU INT8.
- The last 12 messages are kept to limit latency.
- The microphone is off during playback so the assistant does not hear itself.
