# -----------------------------
# IMPORTS
# -----------------------------
import streamlit as st
from auth import create_token, verify_token
from db import get_customer_id, get_balance, update_balance, get_transactions, add_customer
import re
import speech_recognition as sr
import pyttsx3
from gtts import gTTS
from playsound import playsound
import uuid
import os

# -----------------------------
# VOICE ENGINE SETUP
# -----------------------------
engine = pyttsx3.init()

def speak(text):
    try:
        tts = gTTS(text=text, lang='en')
        filename = f"voice_{uuid.uuid4().hex}.mp3"
        tts.save(filename)
        playsound(filename)
        os.remove(filename)
    except Exception as e:
        st.error(f"Voice error: {e}")


def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        st.info("🎤 Listening...")
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)
        st.success(f"You said: {text}")
        return text
    except:
        st.error("❌ Could not understand")
        return ""
# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Bank Chatbot", page_icon="🏦")

st.title("🏦 Secure Banking Chatbot (JWT)")

# -----------------------------
# SESSION STATE
# -----------------------------
if "token" not in st.session_state:
    st.session_state.token = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# LOGIN / REGISTER UI
# -----------------------------
if not st.session_state.token:

    tab1, tab2 = st.tabs(["🔐 Login", "🆕 Register"])

    # -----------------------------
    # LOGIN TAB
    # -----------------------------
    with tab1:
        st.subheader("Login")

        name = st.text_input("Enter your name", key="login_name")

        if st.button("Login"):
            if get_customer_id(name):
                token = create_token(name)
                st.session_state.token = token
                st.success("Login successful ✅")
                st.rerun()
            else:
                st.error("User not found ❌")

    # -----------------------------
    # REGISTER TAB
    # -----------------------------
    with tab2:
        st.subheader("Create New Account")

        new_name = st.text_input("Enter name", key="reg_name")
        balance = st.number_input("Initial Balance", min_value=0)

        if st.button("Create Account"):
            if new_name.strip() == "":
                st.warning("Enter valid name")
            else:
                result = add_customer(new_name, balance)
                if "successfully" in result:
                    st.success(result)
                else:
                    st.error(result)

# -----------------------------
# CHAT UI
# -----------------------------
else:
    user = verify_token(st.session_state.token)

    if not user:
        st.error("Session expired. Please login again ❌")
        st.session_state.token = None
        st.rerun()

    st.success(f"Welcome {user} 👋")

    # -----------------------------
    # SHOW CHAT HISTORY
    # -----------------------------
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # -----------------------------
    # USER INPUT
    # -----------------------------
    col1, col2 = st.columns([4, 1])

    with col1:
        query = st.chat_input("Ask something...")

    with col2:
        if st.button("🎤"):
            query = listen()

    if query:

        # Add user message
        st.session_state.messages.append({"role": "user", "content": query})

        query_lower = query.lower()
        response = ""

        # -----------------------------
        # BOT LOGIC
        # -----------------------------
        if "balance" in query_lower:
            response = get_balance(user)

        elif "transaction" in query_lower:
            match = re.search(r"\d+", query_lower)
            if match:
                response = get_transactions(user, int(match.group()))
            else:
                response = get_transactions(user)

        elif "deposit" in query_lower:
            match = re.search(r"\d+", query_lower)
            if match:
                response = update_balance(user, int(match.group()), "credit")
            else:
                response = "⚠️ Enter amount (e.g., deposit 5000)"

        elif "withdraw" in query_lower:
            match = re.search(r"\d+", query_lower)
            if match:
                response = update_balance(user, int(match.group()), "debit")
            else:
                response = "⚠️ Enter amount (e.g., withdraw 2000)"

        else:
            response = "🤖 Try: balance / deposit / withdraw / transactions"

        # Add bot response
        st.session_state.messages.append({"role": "assistant", "content": response})
        speak(response)
        st.rerun()

    # -----------------------------
    # LOGOUT BUTTON
    # -----------------------------
    if st.button("Logout"):
        st.session_state.token = None
        st.session_state.messages = []
        st.rerun()