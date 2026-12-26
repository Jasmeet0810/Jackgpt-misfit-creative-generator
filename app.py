import os

import streamlit as st

from ideas import VOICES, built_in, with_ai

AI_IDEAS_PER_VISIT = 5

st.set_page_config(page_title="JackGPT: the misfit creative generator", page_icon="🌀")
st.title("JackGPT")
st.write("Give it a brief, pick a personality, and get a brand idea with a first step to try.")


def api_key() -> str:
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except (FileNotFoundError, KeyError):
        return os.environ.get("ANTHROPIC_API_KEY", "")


with st.form("brief"):
    voice = st.radio("Personality", list(VOICES), horizontal=True)
    brief = st.text_input("Your brief", placeholder="A pop-up bookshop on a train", max_chars=200)
    sent = st.form_submit_button("Give me an idea", type="primary")

if sent and not brief.strip():
    st.warning("Write a brief first, even three words.")
elif sent:
    key, used, idea = api_key(), st.session_state.get("used", 0), None
    if key and used < AI_IDEAS_PER_VISIT:
        with st.spinner("Thinking…"):
            idea = with_ai(voice, brief.strip(), key)
        st.session_state["used"] = used + 1
    source = "Written by AI" if idea else "Written by the built-in idea writer"
    st.subheader(f"{voice} says")
    st.markdown(idea or built_in(voice, brief.strip()))
    st.caption(source)

st.caption("Built by [Jasmeet Kaur](https://jasmeet08.vercel.app)")
