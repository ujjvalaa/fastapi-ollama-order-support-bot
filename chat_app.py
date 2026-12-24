import httpx
import streamlit as st

st.title("🛍️ Support Bot")

if "history" not in st.session_state:       # what's shown on screen
    st.session_state.history = []

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

def stream_reply(message):
    history = [{"role": r, "content": t} for r, t in st.session_state.history]
    with httpx.stream("POST", "http://localhost:8000/chat",
                      json={"message": message, "history": history}, timeout=120) as r:
        r.raise_for_status()
        yield from r.iter_text()

if message := st.chat_input("Where is order 4521?"):
    st.chat_message("user").write(message)
    with st.chat_message("assistant"):
        answer = st.write_stream(stream_reply(message))
    st.session_state.history += [("user", message), ("assistant", answer)]