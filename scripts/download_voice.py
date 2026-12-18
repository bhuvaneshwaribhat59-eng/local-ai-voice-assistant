"""Download the default Piper voice (en_US-lessac-medium) into ./voices.

Usage:  python scripts/download_voice.py
Source: https://huggingface.co/rhasspy/piper-voices
"""
import urllib.request
from pathlib import Path

BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium"
FILES = ["en_US-lessac-medium.onnx", "en_US-lessac-medium.onnx.json"]
DEST = Path(__file__).resolve().parent.parent / "voices"


def main() -> None:
    DEST.mkdir(exist_ok=True)
    for name in FILES:
        target = DEST / name
        if target.exists():
            print(f"✔ {name} already present")
            continue
        print(f"Downloading {name} ...")
        urllib.request.urlretrieve(f"{BASE}/{name}", target)
        print(f"✔ saved to {target}")


if __name__ == "__main__":
    main()
