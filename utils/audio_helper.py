# utils/audio_helper.py

import tempfile
from pydub import AudioSegment
import whisper
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()  

# Now you can access GEMINI_API_KEY safely when initializing your client
# gemini_key = os.getenv("GEMINI_API_KEY")
# client = genai.Client(api_key=gemini_key)  # do this in your main.py or models/gemini_api.py

def transcribe_audio(uploaded_file, language="hi"):
    """
    Transcribe audio safely using Whisper.
    language='hi' for Hindi by default.
    Always returns a string.
    """
    try:
        uploaded_file.seek(0)  # Reset file pointer

        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_path = tmp_file.name

        # Convert audio to WAV if necessary
        audio = AudioSegment.from_file(tmp_path)
        audio.export(tmp_path, format="wav")

        # Load Whisper model
        model = whisper.load_model("base")  # or "small", "medium" for faster/slower
        result = model.transcribe(tmp_path, language=language)
        text = result.get("text", "")
        return text.strip() if text else ""

    except Exception as e:
        print("Transcription error:", e)
        return ""
