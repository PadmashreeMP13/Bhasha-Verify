
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load API key from backend/.env
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GNANI_API_KEY")

API_URL = "https://api.vachana.ai/stt/v3"

if not API_KEY:
    raise ValueError("GNANI_API_KEY is missing from backend/.env")

audio_path = BASE_DIR / "bhasha_test.m4a"

if not audio_path.exists():
    raise FileNotFoundError("recording.wav not found in backend folder")

print("Connecting to Gnani Prisma...")

headers = {
    "X-API-Key-ID": API_KEY
}

data = {
    "model": "prisma-v3.0",
    "language_code": "en-IN"
}

try:
    with open(audio_path, "rb") as audio:
        files = {
    "audio_file": (
        "bhasha_test.m4a",
        audio,
        "audio/mp4"
                )
        }
        response = requests.post(
            API_URL,
            headers=headers,
            data=data,
            files=files,
            timeout=60
        )

    print("\nHTTP Status:", response.status_code)

    if response.ok:
        result = response.json()

        print("\nSUCCESS!")
        print("Transcript:", result.get("transcript"))
        print("Model:", result.get("model"))
        print("Detected Language:",
              result.get("detected_language_code"))
        print("Processing Time:",
              result.get("processing_time"))

    else:
        print("\nAPI ERROR:")
        print(response.text)

except requests.RequestException as error:
    print("\nConnection failed:", error)
