# assets/image_gen.py

from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import os
from dotenv import load_dotenv

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=gemini_key)

def run_image_generation(prompt):
    try:
        print("Sending request to Gemini API...")
        
        response = client.models.generate_content(
            model="gemini-2.5-flash-image-preview",  # Check if this model is accessible
            contents=[prompt]
        )

        print("Response received!")
        print(response)

        # Extract image from response
        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                image = Image.open(BytesIO(part.inline_data.data))
                image_path = "generated_image.png"
                image.save(image_path)
                print("Image saved at", image_path)
                return image_path

        print("No image found in response.")
        return None

    except Exception as e:
        print("Error during image generation:", e)
        return None
