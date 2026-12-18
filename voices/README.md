# Piper voices

Voice model files are large and are **not committed** to Git.

Download the default voice (`en_US-lessac-medium`) with:

```bash
python scripts/download_voice.py
```

Or download manually from https://huggingface.co/rhasspy/piper-voices and place **both** files here:

- `en_US-lessac-medium.onnx`
- `en_US-lessac-medium.onnx.json`  (the name must be the `.onnx` name + `.json`)

Check the voice's model card for its license before redistributing it.
