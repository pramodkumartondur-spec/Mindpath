"""Streamlit chat interface for MindPath AI.

Run:  streamlit run app.py
"""
import streamlit as st

from chatbot import DISCLAIMER, GREETING, MODEL, stream_reply

st.set_page_config(page_title="MindPath AI", page_icon="🧠")
st.title("MindPath AI 🧠")
st.caption("Student wellness and career guidance assistant")
st.info(DISCLAIMER)

with st.sidebar:
    st.header("About")
    st.write("Ask about stress, motivation, sleep, resumes, interviews, skills or career choices.")
    st.caption(f"Model: {MODEL}")
    if st.button("Start new chat"):
        st.session_state.history = []
        st.rerun()
    st.markdown("**Need urgent help?** Tele-MANAS: 14416 (India, 24x7). Emergency: 112.")

if "history" not in st.session_state:
    st.session_state.history = []

st.chat_message("assistant").write(GREETING)
for m in st.session_state.history:
    st.chat_message(m["role"]).write(m["content"])

prompt = st.chat_input("Type your message here...")
if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    with st.chat_message("assistant"):
        reply = st.write_stream(stream_reply(st.session_state.history))
    st.session_state.history.append({"role": "assistant", "content": reply})
