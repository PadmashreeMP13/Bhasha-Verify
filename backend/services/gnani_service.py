FFMPEG_PATH = r"C:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
import os
import requests
import subprocess
import tempfile
from pathlib import Path
from dotenv import load_dotenv
import shutil

if not os.path.isfile(FFMPEG_PATH):
    raise FileNotFoundError(f"FFmpeg not found: {FFMPEG_PATH}")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / "backend" / ".env")

GNANI_API_KEY = os.getenv("GNANI_API_KEY")
GNANI_API_URL = "https://api.vachana.ai/stt/v3"


def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    language: str = "en-IN",
    content_type: str | None = None
):
    if not GNANI_API_KEY:
        raise ValueError("Gnani API key is missing.")

    if not audio_bytes:
        raise ValueError("Audio file is empty.")

    # Save browser recording temporarily
    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = Path(temp_dir) / "recording.webm"
        output_path = Path(temp_dir) / "recording.wav"

        input_path.write_bytes(audio_bytes)

        # Convert WebM to WAV
        # Convert WebM to WAV
        conversion = subprocess.run(
    [
        FFMPEG_PATH,
        "-y",
        "-i", str(input_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(output_path)
    ],
    capture_output=True,
    text=True
)

        if conversion.returncode != 0:
            raise RuntimeError(
                f"Audio conversion failed: {conversion.stderr[-1500:]}"
            )

        wav_bytes = output_path.read_bytes()

    headers = {
        "X-API-Key-ID": GNANI_API_KEY
    }

    data = {
        "model": "prisma-v3.0",
        "language_code": language
    }

    files = {
        "audio_file": (
            "recording.wav",
            wav_bytes,
            "audio/wav"
        )
    }

    response = requests.post(
        GNANI_API_URL,
        headers=headers,
        data=data,
        files=files,
        timeout=60
    )

    if not response.ok:
        raise RuntimeError(
            f"Gnani API error ({response.status_code}): {response.text}"
        )

    result = response.json()

    return {
        "transcript": result.get("transcript", ""),
        "model": result.get("model"),
        "detected_language": result.get("detected_language_code"),
        "processing_time": result.get("processing_time")
    }
