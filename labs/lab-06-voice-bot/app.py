import streamlit as st
import os
import time
from utils import get_answer, text_to_speech, autoplay_audio, speech_to_text
from audio_recorder_streamlit import audio_recorder
from streamlit_float import *

# Float feature initialization
float_init()

def initialize_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi! How may I assist you today?"}
        ]
    # if "audio_initialized" not in st.session_state:
    #     st.session_state.audio_initialized = False

initialize_session_state()

st.title("OpenAI Conversational Chatbot ")

# Create footer container for the microphone
footer_container = st.container()
with footer_container:
    audio_bytes = audio_recorder()


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if "timings" not in st.session_state:
    st.session_state.timings = []

if audio_bytes:
    # Write the audio bytes to a file
    with st.spinner("Transcribing..."):
        webm_file_path = "temp_audio.mp3"
        with open(webm_file_path, "wb") as f:
            f.write(audio_bytes)

        start = time.perf_counter()                       # ⏱️ stage 1: speech-to-text
        transcript = speech_to_text(webm_file_path)
        st.session_state.stt_seconds = time.perf_counter() - start

        if transcript:
            st.session_state.messages.append({"role": "user", "content": transcript})
            with st.chat_message("user"):
                st.write(transcript)
            os.remove(webm_file_path)

if st.session_state.messages[-1]["role"] != "assistant":
    with st.chat_message("assistant"):
        with st.spinner("Thinking🤔..."):
            start = time.perf_counter()                   # ⏱️ stage 2: LLM reply
            final_response = get_answer(st.session_state.messages)
            llm_seconds = time.perf_counter() - start
        with st.spinner("Generating audio response..."):
            start = time.perf_counter()                   # ⏱️ stage 3: text-to-speech
            audio_file = text_to_speech(final_response)
            tts_seconds = time.perf_counter() - start
            autoplay_audio(audio_file)
        st.write(final_response)
        st.session_state.messages.append({"role": "assistant", "content": final_response})
        os.remove(audio_file)

    # Record this run: the total is how long the user waits in silence before hearing a reply
    stt_seconds = st.session_state.get("stt_seconds", 0.0)
    stages = {"Speech-to-text": stt_seconds, "LLM reply": llm_seconds, "Text-to-speech": tts_seconds}
    st.session_state.timings.append({
        "Run": len(st.session_state.timings) + 1,
        **{name: round(sec, 2) for name, sec in stages.items()},
        "Total silence": round(sum(stages.values()), 2),
        "Slowest": max(stages, key=stages.get),
    })

# Float the footer container and provide CSS to target it with
footer_container.float("bottom: 0rem;")


# ── Latency table ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.subheader("⏱️ Latency per run (seconds)")
    if st.session_state.timings:
        st.dataframe(st.session_state.timings, hide_index=True)
    else:
        st.caption("Ask a question with the mic to record a run.")