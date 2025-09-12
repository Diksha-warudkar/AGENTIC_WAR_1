# main.py
import streamlit as st
from models.gemini_api import call_gemini
from PIL import Image
from assets.image_gen import run_image_generation
from utils.audio_helper import transcribe_audio
from datetime import date
import time
import pyttsx3
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()  # This will load environment variables from .env in your local environment
API_KEY = os.getenv("API_KEY") or st.secrets["API_KEY"]


# -----------------------------
# Streamlit Config
# -----------------------------
st.set_page_config(page_title="Neural Nexus – Connect with AI", layout="wide")

# Show main page title and description
st.title("Neural Nexus – Connect with AI")
st.markdown("""
> Welcome to **Neural Nexus**!  
Explore multi-modal AI interaction through Text, Voice, and Image generation.  
Choose your persona, model, and start building conversations with intelligent agents.
""")

# Load environment and API key
load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")
from google import genai
client = genai.Client(api_key=gemini_key)

# -----------------------------
# Gradient Background + CSS for bars
# -----------------------------
st.markdown("""
    <style>
    @keyframes gradientBG {
        0% {background-position: 0% 50%;}
        50% {background-position: 100% 50%;}
        100% {background-position: 0% 50%;}
    }
    .stApp {
        background-color: var(--wpex-bg-color);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
    }
    .bar-radio .streamlit-expanderHeader {
        background-color: #A0D9FF;
        padding: 10px;
        border-radius: 8px;
        margin-bottom: 8px;
        color: black;
        font-weight: bold;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .bar-radio .streamlit-expanderHeader:hover {
        background-color: #42C0FF;
        transform: scale(1.03);
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------------
# Sidebar Settings
# -----------------------------
st.sidebar.header("Agent Settings")
agent_name = st.sidebar.text_input("Agent Name", "MyAgent")
persona = st.sidebar.selectbox("AI Persona", ["Friendly", "Professional", "Sarcastic", "Coach"])
selected_llm = st.sidebar.selectbox("LLM Model", ["Gemini", "GPT-4", "GPT-4 Turbo"])
st.sidebar.markdown("---")

# -----------------------------
# Tab selection using radio buttons
# -----------------------------
section = st.sidebar.radio("Select Section", ["💬 Text GPT", "🎤 Vocal GPT", "🖼️ Image Generation"])

# -----------------------------
# Chat History
# -----------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

def update_chat(user_input, ai_response):
    st.session_state.chat_history.append({"User": user_input, "AI": ai_response})

# -----------------------------
# Section 1: Text GPT
# -----------------------------
if section == "💬 Text GPT":
    st.header("💬 Text GPT")
    user_text = st.text_area("Type your message here:", height=120)

    if st.button("Send Text"):
        if user_text.strip():
            with st.spinner("Generating AI response..."):
                try:
                    response = call_gemini(user_text.strip(), persona=persona)
                    placeholder = st.empty()
                    text_out = ""
                    for char in response:
                        text_out += char
                        placeholder.text_area(f"🤖 {agent_name} ({persona}) Response", value=text_out, height=200)
                        time.sleep(0.01)
                    update_chat(user_text, response)

                    # Text-to-Speech
                    engine = pyttsx3.init()
                    engine.say(response)
                    engine.runAndWait()
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Please enter a message.")

# -----------------------------
# Section 2: Voice GPT
# -----------------------------
elif section == "🎤 Vocal GPT":
    st.header("🎤 Vocal GPT")
    uploaded_audio = st.file_uploader(
        "Upload audio (wav, mp3, m4a)",
        type=["wav", "mp3", "m4a"]
    )

    if uploaded_audio:
        with st.spinner("Transcribing audio..."):
            try:
                transcript = transcribe_audio(uploaded_audio, language="hi")
                if transcript:
                    st.success("Transcription complete!")
                    st.write("You said:", transcript)

                    if st.button("Get Voice Response"):
                        response = call_gemini(transcript.strip(), persona=persona)
                        st.text_area(f"🤖 {agent_name} ({persona}) Response", value=response, height=200)
                        update_chat(transcript, response)

                        # Text-to-Speech
                        engine = pyttsx3.init()
                        engine.say(response)
                        engine.runAndWait()
                else:
                    st.error("Could not transcribe audio. Try a clearer or longer file.")
            except Exception as e:
                st.error(f"Error transcribing audio: {e}")

# -----------------------------
# Section 3: Image Generation
# -----------------------------
elif section == "🖼️ Image Generation":
    st.header("🖼️ Image Generation")
    image_prompt = st.text_input("Enter image prompt:")

    if st.button("Generate Image"):
        if image_prompt.strip() != "":
            with st.spinner("Generating image..."):
                try:
                    image_path = run_image_generation(image_prompt.strip())
                    if image_path:
                        image = Image.open(image_path)
                        st.image(image, caption="Generated Image", use_column_width=True)
                    else:
                        st.error("Failed to generate image. Please try again.")
                except Exception as e:
                    st.error(f"Image generation failed: {e}")
        else:
            st.warning("Please enter a prompt to generate an image.")

# -----------------------------
# Chat History / Analytics Panel
# -----------------------------
st.markdown("---")
st.header("📊 Chat History & Analytics")
st.write(f"Total Queries: {len(st.session_state.chat_history)}")
if st.session_state.chat_history:
    df = pd.DataFrame(st.session_state.chat_history)
    st.dataframe(df.tail(5))
    if st.button("Download Chat History"):
        df.to_csv("chat_history.csv", index=False)
        st.success("Chat history downloaded as CSV")

# -----------------------------
# Footer
# -----------------------------
st.markdown("---")
st.markdown("Made with passion for Agenti_War_1 Hackathon")
