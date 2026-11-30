import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Gemini Chatbot", page_icon="💬")
st.title("TalkIt")

@st.cache_resource
def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("Palihug i-set una ang GEMINI_API_KEY environment variable.")
        st.stop()
    return genai.Client(api_key=api_key)

def get_chat_session(client: genai.Client):
    if "chat" not in st.session_state:
        st.session_state.chat = client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a helpful, concise, and friendly AI assistant. "
                    "Answer questions directly, ask clarifying questions when helpful, "
                    "and admit when you don't know something."
                ),
                temperature=0.7,
            ),
        )
    return st.session_state.chat

if "messages" not in st.session_state:
    st.session_state.messages = []

client = get_client()
chat = get_chat_session(client)

# Ipakita ang daan nga mensahe
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input gikan sa user
if prompt := st.chat_input("Type a message..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            def stream_reply():
                for chunk in chat.send_message_stream(prompt):
                    if chunk.text:
                        yield chunk.text

            full_response = st.write_stream(stream_reply())

            st.session_state.messages.append({
                "role": "assistant",
                "content": full_response
            })

        except Exception as e:
            st.error(f"Gemini API Error: {e}")
