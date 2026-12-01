import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
    raise ValueError(
        "Gemini API key not found. Check your .env file or Windows environment variable."
    )

GEMINI_MODEL = "gemini-3.5-flash-lite"
