# models/gemini_api.py

import os
from dotenv import load_dotenv

try:
    from google import genai  # Gemini SDK
except ImportError:
    # Fallback: dummy function if SDK is not installed
    def call_gemini(prompt):
        return f"🤖 AI Response to: {prompt}"
else:
    # Load API key from .env
    load_dotenv()
    os.environ["GENAI_API_KEY"] = os.getenv("GEMINI_API_KEY")
    client = genai.Client()
     
   
     
def call_gemini(prompt, persona="Friendly"):
    """
            Call Gemini API safely with optional persona. Always returns a string.
    """
    if not prompt:
        prompt = ""

    # Prepend persona to the prompt
    full_prompt = f"[Persona: {persona}]\n{prompt}"

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[full_prompt]
        )
        return response.text or ""
    except Exception as e:
        return f"Error: {e}"
