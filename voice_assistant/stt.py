"""Speech to text with Faster-Whisper on CPU."""
from functools import lru_cache

from faster_whisper import WhisperModel

from . import config


@lru_cache(maxsize=1)
def _model():
    return WhisperModel(config.WHISPER_SIZE, device="cpu", compute_type="int8")


def _run(path, language=None):
    segments, info = _model().transcribe(path, vad_filter=True, language=language)
    return " ".join(s.text.strip() for s in segments).strip(), info.language


def transcribe_audio(path, language=None):
    """Return (text, language code). language=None means auto-detect."""
    text, detected = _run(path, language)
    if language is None and detected == "ur":
        text, detected = _run(path, "hi")
    return text, detected
