import streamlit as st
from groq import Groq

api_key = st.secrets.get("AI_API_KEY")
if api_key is None:
    st.error("No API key set - the AI feature will be skipped, not crash.")
    st.stop()

st.title(":rainbow[Chat with GPT]")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Enter your prompt here.")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    client = Groq(api_key=api_key)
    with st.spinner("Thinking..."):
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=st.session_state.messages,
        )

    reply = completion.choices[0].message.content
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)
    