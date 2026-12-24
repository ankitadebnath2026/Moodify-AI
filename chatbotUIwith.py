
import streamlit as st
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import (
    AIMessage,
    SystemMessage,
    HumanMessage
)

# ---------------- LOAD ENVIRONMENT ----------------
load_dotenv()

# ---------------- MODEL ----------------
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Mood Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Moodify AI – Multi-Personality Chatbot")
st.caption("Choose an AI personality and start chatting!")

# ---------------- MODE SELECTION ----------------
mode_choice = st.radio(
    "Choose your AI Mode:",
    ["😡 Angry", "😂 Funny", "😢 Sad"],
    horizontal=True
)

# ---------------- PERSONALITY ----------------
if mode_choice == "😡 Angry":
    mode = (
        "You are an angry AI agent. "
        "Respond aggressively and impatiently, "
        "but do not insult or threaten the user."
    )

elif mode_choice == "😂 Funny":
    mode = (
        "You are a very funny AI agent. "
        "Respond with humor, jokes and entertaining answers."
    )

else:
    mode = (
        "You are a very sad AI agent. "
        "Respond in a sad, emotional and melancholic tone."
    )

# ---------------- SESSION MEMORY ----------------
if (
    "messages" not in st.session_state
    or st.session_state.get("current_mode") != mode
):
    st.session_state.current_mode = mode
    st.session_state.messages = [
        SystemMessage(content=mode)
    ]

# ---------------- EXTRACT TEXT ----------------
def extract_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, str):
                text_parts.append(item)

            elif isinstance(item, dict):
                if item.get("type") == "text":
                    text_parts.append(item.get("text", ""))

        return "\n".join(text_parts)

    return str(content)

# ---------------- DISPLAY CHAT HISTORY ----------------
for msg in st.session_state.messages:

    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.write(msg.content)

    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
            st.write(extract_text(msg.content))

# ---------------- USER INPUT ----------------
user_input = st.chat_input("Say something...")

if user_input:

    if user_input.strip() == "0":
        st.warning("Conversation ended!")
        st.stop()

    # Display user message
    st.session_state.messages.append(
        HumanMessage(content=user_input)
    )

    with st.chat_message("user"):
        st.write(user_input)

    # Get AI response
    try:
        with st.chat_message("assistant"):
            with st.spinner("AI is thinking..."):

                response = model.invoke(
                    st.session_state.messages
                )

                # Extract only text
                ai_reply = extract_text(response.content)

                # Save AI response
                st.session_state.messages.append(
                    AIMessage(content=ai_reply)
                )

                st.write(ai_reply)

    except Exception as e:
        st.session_state.messages.pop()
        st.error(f"Error: {e}")

# ---------------- RESET CHAT ----------------
st.divider()

if st.button("🔄 Reset Chat"):
    st.session_state.messages = [
        SystemMessage(content=mode)
    ]
    st.rerun()
