# Local AI Voice Assistant

A voice assistant that runs on your own computer using open-weight models. You speak, it transcribes, a local LLM answers, and the reply is spoken back. No hosted AI inference API is used.

**Demo video:** https://www.loom.com/share/c87a89e6c19e47e5932920a2257aebce

## Architecture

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

More detail in [docs/architecture.md](docs/architecture.md).

## Models

| Stage | Model |
|-------|-------|
| Speech to text | Faster-Whisper `base` (CPU, INT8) |
| Language model | `qwen2.5:3b` via Ollama |
| Text to speech | Piper `en_US-lessac-medium`, `hi_IN-pratham-medium` |

## Features

- Hands-free continuous conversation with voice activity detection
- Single-question recording mode
- Context across turns
- English, Hindi and automatic language selection
- Stop button, plus optional voice interruption (headphones only)
- Saved chats that can be reopened, and conversation download
- Per-stage latency log

## Setup

Requirements: Python 3.11 or 3.12, [Ollama](https://ollama.com/download) (running), a microphone and speakers. CPU only; 8 GB RAM or more is suggested.

```bash
# Windows
setup.bat

# macOS / Linux (Linux may need: sudo apt install libportaudio2)
sh setup.sh
```

Setup downloads the models, so it needs an internet connection.

## Run

```bash
# Windows
run.bat

# macOS / Linux
sh run.sh
```

Then switch on **Hands-free conversation**.

## How it works

1. **Listen:** WebRTC VAD waits for speech and stops recording after 0.9 s of silence (30 s maximum).
2. **Transcribe:** Faster-Whisper converts the recording to text. In Auto mode, audio detected as Urdu is transcribed again as Hindi.
3. **Answer:** The system prompt and the last 12 messages go to Ollama. Replies are capped at 200 tokens.
4. **Speak:** Piper uses the Hindi voice if the reply contains Devanagari, otherwise the English voice.
5. **Repeat:** In hands-free mode the app starts listening again.

## Using the app

- Choose **English**, **Hindi** or **Auto** in the sidebar.
- Switch on **Hands-free conversation**, or record one question and press **Process voice**.
- **Stop speaking** cuts off a reply. With headphones, you can also enable **Interrupt by voice**.
- Chats are saved locally in `conversations/` and can be reopened from the sidebar.
- **Latency log** shows the STT, LLM, TTS and total time for each turn. In hands-free mode, TTS covers speech generation only, while total also includes playback.

## Troubleshooting

| Problem | What to do |
|---------|------------|
| "Ollama request failed" | Start Ollama, then run `ollama pull qwen2.5:3b` |
| "Voice file not found" | Run the setup script again |
| "Microphone problem" | Check that a microphone is connected and that apps are allowed to use it |
| First reply is slow | Models are loading; Whisper may also download on first use |

## Configuration

These environment variables override the defaults in `voice_assistant/config.py`: `OLLAMA_MODEL`, `OLLAMA_URL`, `WHISPER_SIZE`, `PIPER_MODEL`, `PIPER_HINDI_MODEL`. The setup script downloads only the default models.

## Project structure

```
├── app.py               # Streamlit UI and turn handling
├── voice_assistant/     # Config, live audio, STT, LLM and TTS modules
├── docs/
│   ├── architecture.md
│   └── results.md       # Hardware, latency and functional tests
├── requirements.txt
├── setup.bat / setup.sh
└── run.bat / run.sh
```

## Performance

Hardware details, measured latency and test results are in [docs/results.md](docs/results.md).

## Limitations

- Uses the microphone and speakers of the machine running the app.
- Voice interruption needs headphones.
- Replies are not streamed.

## License

[MIT](LICENSE)
