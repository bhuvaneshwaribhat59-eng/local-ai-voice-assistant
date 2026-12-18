"""Speech-to-Text with Faster-Whisper (CPU, INT8 by default)."""
from functools import lru_cache

from . import config


@lru_cache(maxsize=1)
def load_whisper():
    from faster_whisper import WhisperModel

    # CPU INT8 is the most portable setting for a laptop without CUDA.
    return WhisperModel(config.WHISPER_SIZE, device="cpu", compute_type="int8")


def transcribe_audio(audio_path: str) -> tuple[str, str]:
    """Return (transcript, detected_language_code).

    The language is auto-detected, which is what enables Hindi + English input.
    """
    model = load_whisper()
    segments, info = model.transcribe(audio_path, beam_size=1, vad_filter=True)
    text = " ".join(segment.text.strip() for segment in segments).strip()
    return text, info.language
