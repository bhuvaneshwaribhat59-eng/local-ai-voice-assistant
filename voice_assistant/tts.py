"""Text-to-Speech with the Piper command-line program."""
import subprocess
import sys
import tempfile
from pathlib import Path

from . import config


def speak_with_piper(text: str) -> Path:
    """Synthesize `text` to a WAV file and return its path."""
    model_path = Path(config.PIPER_MODEL)
    config_path = Path(str(model_path) + ".json")
    if not model_path.exists() or not config_path.exists():
        raise FileNotFoundError(
            f"Piper voice not found at {model_path} (+ .onnx.json). "
            "Run `python scripts/download_voice.py` or see voices/README.md."
        )

    out = tempfile.NamedTemporaryFile(suffix=".wav", prefix="reply_", delete=False)
    out.close()

    # `python -m piper` uses the interpreter of the active virtual environment,
    # so it works even when the `piper` executable is not on PATH.
    result = subprocess.run(
        [sys.executable, "-m", "piper", "--model", str(model_path), "--output_file", out.name],
        input=text,
        text=True,
        capture_output=True,
        timeout=90,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Piper could not synthesize speech.")
    return Path(out.name)
