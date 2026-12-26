# Test results & measured latency

> Fill this in from **your own machine**. Do not report numbers you did not measure.

## Hardware

| Item | Value |
|------|-------|
| CPU | |
| RAM | |
| GPU | None (CPU INT8) |
| OS | |
| Python | |

## Models

| Stage | Model | Size on disk |
|-------|-------|--------------|
| STT | Faster-Whisper `base` (INT8) | |
| LLM | `qwen2.5:3b` via Ollama | |
| TTS | Piper `en_US-lessac-medium`, `hi_IN-pratham-medium` | |

## Latency (`python scripts/benchmark.py sample.wav --runs 3`)

Utterance length: ___ s

| Run | STT (s) | LLM (s) | TTS (s) | Total (s) |
|-----|---------|---------|---------|-----------|
| Cold (includes model load) | | | | |
| Warm median | | | | |

## Functional tests

| # | Prompt | STT OK | LLM OK | TTS OK | Notes |
|---|--------|--------|--------|--------|-------|
| 1 | "Hello, introduce yourself." | | | | |
| 2 | "What is a microcontroller?" | | | | |
| 3 | "Can you explain that in simpler words?" (context) | | | | |
| 4 | "Give me three examples." (context) | | | | |
| 5 | Short question in Hindi | | | | Uses the Hindi voice |
