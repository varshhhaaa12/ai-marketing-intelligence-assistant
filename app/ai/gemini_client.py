
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Locate project root .env file
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

# Load environment variables
load_dotenv(dotenv_path=ENV_PATH, override=True)

# Get API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY or not API_KEY.strip():
    raise ValueError("GEMINI_API_KEY not found in .env file")

API_KEY = API_KEY.strip()

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_response(prompt: str) -> str:
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Empty Gemini response")

            return response.text

        except Exception as e:
            error = str(e)

            if "503" in error or "UNAVAILABLE" in error:
                if attempt < 2:
                    print("Gemini busy. Retrying...")
                    time.sleep(5 * (attempt + 1))
                    continue

            raise RuntimeError(f"Gemini API error: {error}")