"""Hands-free microphone capture and playback (uses this computer's mic and speakers)."""
import collections
import tempfile
import wave

import numpy as np
import sounddevice as sd
import webrtcvad

SAMPLE_RATE = 16000
FRAME_MS = 30
FRAME_SAMPLES = SAMPLE_RATE * FRAME_MS // 1000


def listen(wait_s=3.0, silence_s=0.9, max_s=30.0, aggressiveness=3):
    """Wait for speech and return the path of a WAV file, or None if nobody spoke.

    Recording ends after `silence_s` of quiet or after `max_s` in total.
    """
    vad = webrtcvad.Vad(aggressiveness)
    pre_roll = collections.deque(maxlen=10)  # 300 ms, so the first word is not cut
    frames, started, silent, waited = [], False, 0, 0

    with sd.RawInputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16",
                           blocksize=FRAME_SAMPLES) as stream:
        while True:
            data, _ = stream.read(FRAME_SAMPLES)
            frame = bytes(data)
            speech = vad.is_speech(frame, SAMPLE_RATE)

            if not started:
                pre_roll.append((frame, speech))
                waited += 1
                # start only if most of the recent frames are speech (ignores clicks)
                if sum(s for _, s in pre_roll) >= 6:
                    started = True
                    frames = [f for f, _ in pre_roll]
                elif waited * FRAME_MS >= wait_s * 1000:
                    return None
            else:
                frames.append(frame)
                silent = 0 if speech else silent + 1
                if silent * FRAME_MS >= silence_s * 1000 or len(frames) * FRAME_MS >= max_s * 1000:
                    break

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        path = tmp.name
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(b"".join(frames))
    return path


def play(wav_path, on_tick, voice_interrupt=False):
    """Play a 16-bit WAV file. It can be cut off by a button or by your voice.

    `on_tick` is called while playing, which lets Streamlit react to a button click.
    Use voice_interrupt only with headphones, or the reply will interrupt itself.
    """
    with wave.open(str(wav_path), "rb") as wav:
        rate, channels = wav.getframerate(), wav.getnchannels()
        audio = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16)
    vad = webrtcvad.Vad(3)
    recent = collections.deque(maxlen=12)
    mic = None
    try:
        if voice_interrupt:
            mic = sd.RawInputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16",
                                    blocksize=FRAME_SAMPLES)
            mic.start()
        sd.play(audio.reshape(-1, channels), rate)
        while sd.get_stream().active:
            on_tick()
            if mic is None:
                sd.sleep(100)
                continue
            data, _ = mic.read(FRAME_SAMPLES)
            recent.append(vad.is_speech(bytes(data), SAMPLE_RATE))
            if sum(recent) >= 10:
                break
    finally:
        sd.stop()
        if mic is not None:
            mic.close()
