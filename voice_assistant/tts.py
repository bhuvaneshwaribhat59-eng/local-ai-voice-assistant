"""Text to speech with Piper, run as a subprocess."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from . import config


def speak_with_piper(text):
    """Create a WAV file for the text and return its path."""
    hindi = re.search(r"[\u0900-\u097F]", text)
    model = config.PIPER_HINDI_MODEL if hindi else config.PIPER_MODEL
    if not Path(model).exists():
        raise FileNotFoundError(f"Voice file not found: {model}. Run the setup script.")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        path = Path(tmp.name)
    subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", str(path), "--", text],
                   check=True, capture_output=True, timeout=120)
    return path
