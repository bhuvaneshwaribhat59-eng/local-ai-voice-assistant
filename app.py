"""Streamlit UI for the Local AI Voice Assistant."""
import os
import tempfile
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

from voice_assistant import config
from voice_assistant.live import listen, play
from voice_assistant.llm import ask_local_llm
from voice_assistant.stt import transcribe_audio
from voice_assistant.tts import speak_with_piper

APP_TITLE = "Local AI Voice Assistant"
SAVE_DIR = Path(__file__).parent / "conversations"

def load_chat(path):
    """Read a saved chat file back into a list of messages."""
    messages = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("You: "):
            messages.append({"role": "user", "content": line[5:]})
        elif line.startswith("Assistant: "):
            messages.append({"role": "assistant", "content": line[11:]})
        elif line and messages:
            messages[-1]["content"] += "\n" + line
    return messages


st.set_page_config(page_title=APP_TITLE, page_icon="🎙️", layout="centered")
st.title("🎙️ Local AI Voice Assistant")
st.caption("Speech-to-Text → Local LLM → Text-to-Speech")
st.info(
    "All models run locally on this computer. The first run is slower because "
    "models are loaded (and Whisper may download on first use)."
)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]
if "save_file" not in st.session_state:
    st.session_state.save_file = SAVE_DIR / f"chat_{datetime.now():%Y-%m-%d_%H-%M-%S}.txt"
if "latency_log" not in st.session_state:
    st.session_state.latency_log = []

with st.sidebar:
    choice = st.selectbox("I will speak in", ["English", "Hindi", "Auto"])
    speech_language = {"English": "en", "Hindi": "hi", "Auto": None}[choice]
    voice_interrupt = st.checkbox("Interrupt by voice (headphones only)")
    st.subheader("Saved chats")
    saved = sorted(SAVE_DIR.glob("chat_*.txt"), reverse=True)
    picked = st.selectbox("Old chats", saved, format_func=lambda p: p.stem[5:])
    if saved and st.button("Open and continue"):
        st.session_state.messages = st.session_state.messages[:1] + load_chat(picked)
        st.session_state.save_file = picked
        st.session_state.latency_log = []
        st.rerun()
    st.subheader("Configuration")
    st.write(f"LLM: `{config.LLM_MODEL}`")
    st.write(f"Whisper: `{config.WHISPER_SIZE}`")
    st.write(f"Piper voice: `{config.PIPER_MODEL}`")
    if st.button("Clear conversation"):
        del st.session_state["save_file"]
        st.session_state.messages = st.session_state.messages[:1]
        st.session_state.latency_log = []
        st.rerun()

def handle_turn(audio_path, hands_free):
    """Run STT, LLM and TTS for one recorded question."""
    timings = {}
    try:
        t_total = time.perf_counter()

        with st.spinner("1/3 — Transcribing your speech..."):
            t0 = time.perf_counter()
            transcript, language = transcribe_audio(audio_path, speech_language)
            timings["stt"] = time.perf_counter() - t0

        if not transcript:
            st.warning("I couldn't detect speech. Please try recording again.")
        else:
            st.chat_message("user").write(transcript)
            st.session_state.messages.append({"role": "user", "content": transcript})

            with st.spinner("2/3 — Generating a response with the local LLM..."):
                t0 = time.perf_counter()
                answer = ask_local_llm(st.session_state.messages)
                timings["llm"] = time.perf_counter() - t0
            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.chat_message("assistant").write(answer)
            SAVE_DIR.mkdir(exist_ok=True)
            with open(st.session_state.save_file, "a", encoding="utf-8") as f:
                f.write(f"You: {transcript}\nAssistant: {answer}\n\n")

            with st.spinner("3/3 — Generating speech..."):
                t0 = time.perf_counter()
                try:
                    wav_path = speak_with_piper(answer)
                    timings["tts"] = time.perf_counter() - t0
                    if hands_free:
                        play(wav_path, lambda: status.info("Speaking..."), voice_interrupt)
                    else:
                        st.audio(wav_path.read_bytes(), format="audio/wav", autoplay=True)
                    os.remove(wav_path)
                except Exception as tts_error:
                    st.warning(f"Text response is ready, but TTS needs setup: {tts_error}")

            timings["total"] = time.perf_counter() - t_total
            st.session_state.latency_log.append(
                {"turn": len(st.session_state.latency_log) + 1, "language": language,
                 **{k: round(v, 2) for k, v in timings.items()}}
            )
            st.caption(
                " · ".join(f"{k.upper()} {v:.2f}s" for k, v in timings.items())
            )
    except Exception as error:
        st.error(f"Something went wrong: {error}")
    finally:
        try:
            os.remove(audio_path)
        except OSError:
            pass


st.subheader("Conversation")
for item in st.session_state.messages[1:]:
    with st.chat_message(item["role"]):
        st.write(item["content"])

hands_free = st.toggle("Hands-free conversation")

if hands_free:
    st.button("Stop speaking")  # a click reruns the app, which stops the audio
    status = st.empty()
    while True:
        status.info("Listening... speak now. Switch the toggle off to stop.")
        try:
            path = listen()
        except Exception as error:
            status.error(f"Microphone problem: {error}")
            break
        if path:
            status.info("Working on your answer...")
            handle_turn(path, hands_free=True)
else:
    audio = st.audio_input("Or record one question")
    if audio is not None and st.button("Process voice", type="primary"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
            temp_audio.write(audio.getvalue())
        handle_turn(temp_audio.name, hands_free=False)

if len(st.session_state.messages) > 1:
    chat_text = "\n\n".join(
        f"{m['role']}: {m['content']}" for m in st.session_state.messages[1:])
    st.download_button("Download conversation", chat_text.encode("utf-8"), "conversation.txt")

if st.session_state.latency_log:
    with st.expander("Latency log (seconds)"):
        st.dataframe(st.session_state.latency_log, use_container_width=True)

st.divider()
st.caption(
    "Privacy note: audio and prompts are processed by local models. "
    "No hosted AI inference API is used by this application."
)
