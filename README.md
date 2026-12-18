# 🎙️ Local AI Voice Assistant

An end-to-end, fully local voice assistant built with Python and open-weight models.
Speak a question in the browser → it is transcribed, answered by a local LLM, and spoken back.

> Built for the Trikon Software Labs AI Internship technical assignment.
> **No paid or hosted AI inference APIs are used.** STT, LLM and TTS all run on your machine.

```
Microphone → Streamlit → Faster-Whisper (STT) → Ollama / Qwen2.5 (LLM) → Piper (TTS) → Audio playback
                                                      ↑
                                             Conversation history
```

## Features

- 🎤 Browser-based voice recording (Streamlit)
- 📝 Speech-to-text with **Faster-Whisper** (CPU INT8, built-in VAD filter, automatic language detection)
- 🧠 Local LLM (**Qwen2.5 3B** via **Ollama**) with multi-turn conversation context
- 🔊 Local text-to-speech with **Piper**, auto-played in the browser
- ⏱️ Per-stage latency (STT / LLM / TTS / total) shown for every turn, plus a CLI benchmark
- 🧹 Bounded history window to keep latency stable in long chats, and a "Clear conversation" button
- 🌐 Multilingual input: Whisper detects the spoken language (English, Hindi, …) and the LLM replies in kind

## Models

| Stage | Model | Why |
|-------|-------|-----|
| STT | Faster-Whisper `base` | Good accuracy/speed balance on CPU; multilingual |
| LLM | `qwen2.5:3b` (Ollama) | Small enough for 8 GB RAM, supports Hindi and English |
| TTS | Piper `en_US-lessac-medium` | Fast, fully offline, natural-sounding English voice |

All three are configurable via environment variables (see [Configuration](#configuration)).

## Hardware requirements

- 8 GB RAM minimum for the default config (16 GB recommended)
- Any modern x86-64/ARM CPU; **GPU is optional** (the default runs on CPU with INT8)
- ~4 GB free disk (Python packages + Whisper + Qwen2.5-3B + Piper voice)
- Microphone and speakers/headphones
- Windows 10/11, macOS, or Linux · Python 3.10 or 3.11

## Observed performance

Measured numbers, hardware and test results are recorded in [`docs/results.md`](docs/results.md).

<!-- After measuring, paste your summary here, e.g.:
Tested on <CPU>, <RAM>, no GPU. 6 s utterance, warm median: STT x.xs · LLM x.xs · TTS x.xs · total x.xs -->

## Quick start

### 1. Install Ollama and pull the model

Install from https://ollama.com/download, then:

```bash
ollama pull qwen2.5:3b
```

Keep Ollama running in the background. On low-memory machines use `qwen2.5:1.5b` instead.

### 2. Set up Python

```bash
git clone https://github.com/bhuvaneshwaribhat59-eng/local-ai-voice-assistant.git
cd local-ai-voice-assistant

python -m venv .venv
# Windows PowerShell:  .\.venv\Scripts\Activate.ps1   (or .venv\Scripts\activate.bat in cmd)
# macOS / Linux:       source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Download the Piper voice

```bash
python scripts/download_voice.py
```

This fetches `en_US-lessac-medium.onnx` and its `.onnx.json` into `voices/`
(see [`voices/README.md`](voices/README.md) for manual download).

### 4. Run

```bash
streamlit run app.py
```

Open http://localhost:8501, allow microphone access, record a question, and click **Process voice**.

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `OLLAMA_MODEL` | `qwen2.5:3b` | LLM served by Ollama |
| `WHISPER_MODEL` | `base` | Whisper size (`tiny`, `base`, `small`, …) |
| `PIPER_MODEL` | `voices/en_US-lessac-medium.onnx` | Path to Piper voice |
| `MAX_HISTORY_MESSAGES` | `12` | Chat messages kept in the prompt |
| `LLM_TEMPERATURE` | `0.5` | Sampling temperature |

```bash
# macOS / Linux
OLLAMA_MODEL=qwen2.5:1.5b WHISPER_MODEL=tiny streamlit run app.py
```
```powershell
# Windows PowerShell
$env:OLLAMA_MODEL="qwen2.5:1.5b"; $env:WHISPER_MODEL="tiny"; streamlit run app.py
```

## Try it

1. "Hello, introduce yourself."
2. "What is a microcontroller?"
3. "Can you explain that in simpler words?" → tests conversation context
4. "Give me three examples." → tests follow-up context
5. A short question in Hindi → tests multilingual STT/LLM (spoken *replies* need a Hindi Piper voice)

## Measuring latency

```bash
python scripts/benchmark.py my_question.wav --runs 3
```

Reports cold-start (model loading) and warm-run STT / LLM / TTS timings and the warm median.

## Project structure

```
local-ai-voice-assistant/
├── app.py                    # Streamlit UI
├── voice_assistant/
│   ├── config.py             # Env-configurable settings + system prompt
│   ├── stt.py                # Faster-Whisper transcription
│   ├── llm.py                # Ollama chat + history trimming
│   └── tts.py                # Piper speech synthesis
├── scripts/
│   ├── download_voice.py     # Fetch the Piper voice
│   └── benchmark.py          # CLI latency benchmark
├── tests/test_history.py     # Unit tests (history trimming)
├── docs/
│   ├── architecture.md       # Diagram + design decisions
│   ├── architecture.mmd      # Mermaid source
│   └── results.md            # Hardware, latency, test results
├── voices/                   # Piper voice files (git-ignored)
├── requirements.txt
├── requirements-dev.txt
└── LICENSE
```

## Architecture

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

More detail in [`docs/architecture.md`](docs/architecture.md).

## Limitations and future work

- Processes one complete recorded utterance, then a complete answer and audio file. It is **not** real-time streaming.
- No barge-in/interruption handling yet.
- The bundled Piper voice is English-only; Hindi input works through Whisper + Qwen, but Hindi speech output needs a Hindi Piper voice.
- Planned: stream LLM tokens into sentence-level TTS, live VAD capture, interruption support, GPU inference.

## Troubleshooting

**Ollama error / model not found** — make sure Ollama is running, `ollama list` shows `qwen2.5:3b`, and `ollama run qwen2.5:3b` responds.

**Whisper is slow** — set `WHISPER_MODEL=tiny`. The first run also downloads the model. GPU use needs a separately configured CUDA environment.

**Microphone not working** — use Chrome or Edge, allow microphone access for `localhost`, and check OS microphone privacy settings.

**Piper / voice error** — confirm `pip install -r requirements.txt` ran in the active venv, that both `.onnx` and `.onnx.json` exist in `voices/`, or set `PIPER_MODEL` to the right path.

**No speech detected** — record a clear, short sentence with minimal background noise.

## Development

```bash
pip install -r requirements-dev.txt
pytest
```

## Licenses and credits

- [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) · [Ollama](https://ollama.com) · [Qwen](https://github.com/QwenLM) · [Piper](https://github.com/rhasspy/piper) · [Streamlit](https://streamlit.io)
- Piper voices carry their own licenses; check the voice's model card before redistributing it.
- Project code: MIT, see [`LICENSE`](LICENSE).
