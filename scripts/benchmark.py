"""Measure STT / LLM / TTS latency on a WAV file, outside the web UI.

Usage:
    python scripts/benchmark.py path/to/question.wav --runs 3

Run 1 includes model loading (cold start); it is reported separately from the
warm runs so the numbers are honest.
"""
import argparse
import os
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from voice_assistant import config  # noqa: E402
from voice_assistant.llm import ask_local_llm  # noqa: E402
from voice_assistant.stt import transcribe_audio  # noqa: E402
from voice_assistant.tts import speak_with_piper  # noqa: E402


def one_run(wav: str) -> dict:
    t = time.perf_counter()
    text, lang = transcribe_audio(wav)
    stt = time.perf_counter() - t

    t = time.perf_counter()
    answer = ask_local_llm(
        [{"role": "system", "content": config.SYSTEM_PROMPT}, {"role": "user", "content": text}]
    )
    llm = time.perf_counter() - t

    t = time.perf_counter()
    out = speak_with_piper(answer)
    tts = time.perf_counter() - t
    os.remove(out)

    return {"stt": stt, "llm": llm, "tts": tts, "total": stt + llm + tts,
            "text": text, "lang": lang, "answer": answer}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--runs", type=int, default=3, help="number of WARM runs after the cold run")
    args = ap.parse_args()

    print(f"LLM={config.LLM_MODEL}  Whisper={config.WHISPER_SIZE}  Piper={config.PIPER_MODEL}\n")
    cold = one_run(args.wav)
    print(f"Transcript ({cold['lang']}): {cold['text']}")
    print(f"Cold run  : STT {cold['stt']:.2f}s | LLM {cold['llm']:.2f}s | "
          f"TTS {cold['tts']:.2f}s | total {cold['total']:.2f}s")

    warm = [one_run(args.wav) for _ in range(args.runs)]
    for i, r in enumerate(warm, 1):
        print(f"Warm run {i}: STT {r['stt']:.2f}s | LLM {r['llm']:.2f}s | "
              f"TTS {r['tts']:.2f}s | total {r['total']:.2f}s")
    print("\nMedian (warm): " + " | ".join(
        f"{k.upper()} {statistics.median(r[k] for r in warm):.2f}s"
        for k in ("stt", "llm", "tts", "total")))


if __name__ == "__main__":
    main()
