"""Usage: python scripts/benchmark.py sample.wav --runs 3"""
import argparse
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from voice_assistant import config
from voice_assistant.llm import ask_local_llm
from voice_assistant.stt import transcribe_audio
from voice_assistant.tts import speak_with_piper


def run(wav):
    t0 = time.perf_counter()
    text, _ = transcribe_audio(wav)
    t1 = time.perf_counter()
    answer = ask_local_llm([{"role": "system", "content": config.SYSTEM_PROMPT},
                            {"role": "user", "content": text}])
    t2 = time.perf_counter()
    speak_with_piper(answer).unlink()
    t3 = time.perf_counter()
    return [t1 - t0, t2 - t1, t3 - t2, t3 - t0]


parser = argparse.ArgumentParser()
parser.add_argument("wav")
parser.add_argument("--runs", type=int, default=3)
args = parser.parse_args()

show = lambda name, values: print(name, " ".join(
    f"{k}={v:.2f}s" for k, v in zip(["STT", "LLM", "TTS", "Total"], values)))
show("Cold:", run(args.wav))
warm = [run(args.wav) for _ in range(args.runs)]
show("Warm median:", [statistics.median(c) for c in zip(*warm)])
