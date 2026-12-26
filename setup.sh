#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:3b
python -m piper.download_voices en_US-lessac-medium hi_IN-pratham-medium --data-dir voices
echo "Setup finished. Now run: sh run.sh"
