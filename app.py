"""Streamlit UI for the Local AI Voice Assistant."""
import os
import tempfile
import time

import streamlit as st

from voice_assistant import config
from voice_assistant.llm import ask_local_llm
from voice_assistant.stt import transcribe_audio
from voice_assistant.tts import speak_with_piper

APP_TITLE = "Local AI Voice Assistant"

st.set_page_config(page_title=APP_TITLE, page_icon="🎙️", layout="centered")
st.title("🎙️ Local AI Voice Assistant")
st.caption("Speech-to-Text → Local LLM → Text-to-Speech")
st.info(
    "All models run locally on this computer. The first run is slower because "
    "models are loaded (and Whisper may download on first use)."
)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]
if "latency_log" not in st.session_state:
    st.session_state.latency_log = []

with st.sidebar:
    st.subheader("Configuration")
    st.write(f"LLM: `{config.LLM_MODEL}`")
    st.write(f"Whisper: `{config.WHISPER_SIZE}`")
    st.write(f"Piper voice: `{config.PIPER_MODEL}`")
    if st.button("Clear conversation"):
        st.session_state.messages = st.session_state.messages[:1]
        st.session_state.latency_log = []
        st.rerun()

st.subheader("Talk to the assistant")
audio = st.audio_input("Record your question")

if audio is not None and st.button("Process voice", type="primary"):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(audio.getvalue())
        audio_path = temp_audio.name

    timings = {}
    try:
        t_total = time.perf_counter()

        with st.spinner("1/3 — Transcribing your speech..."):
            t0 = time.perf_counter()
            transcript, language = transcribe_audio(audio_path)
            timings["stt"] = time.perf_counter() - t0

        if not transcript:
            st.warning("I couldn't detect speech. Please try recording again.")
        else:
            st.write(f"**You said** ({language}):", transcript)
            st.session_state.messages.append({"role": "user", "content": transcript})

            with st.spinner("2/3 — Generating a response with the local LLM..."):
                t0 = time.perf_counter()
                answer = ask_local_llm(st.session_state.messages)
                timings["llm"] = time.perf_counter() - t0
            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.write("**Assistant:**", answer)

            with st.spinner("3/3 — Generating speech..."):
                t0 = time.perf_counter()
                try:
                    wav_path = speak_with_piper(answer)
                    timings["tts"] = time.perf_counter() - t0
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

if st.session_state.latency_log:
    with st.expander("Latency log (seconds)"):
        st.dataframe(st.session_state.latency_log, use_container_width=True)

st.divider()
st.subheader("Conversation history")
for item in st.session_state.messages[1:]:
    with st.chat_message(item["role"]):
        st.write(item["content"])

st.caption(
    "Privacy note: audio and prompts are processed by local models. "
    "No hosted AI inference API is used by this application."
)
