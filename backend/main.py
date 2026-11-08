
import requests

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from services.gnani_service import transcribe_audio
from database import initialize_database

app = FastAPI(
    title="Bhasha-Verify API",
    description="Multilingual Voice Verification Platform",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    initialize_database()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


ALLOWED_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".ogg",
    ".flac", ".aac", ".webm"
}


def read_audio_file(file):
    filename = file.filename or "recording.wav"

    extension = (
        "." + filename.rsplit(".", 1)[-1].lower()
        if "." in filename else ""
    )

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )

    audio_bytes = file.file.read()

    if not audio_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded audio file is empty."
        )

    return filename, audio_bytes


@app.get("/")
def home():
    return {
        "message": "Welcome to Bhasha-Verify!",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# 1. GNANI SPEECH RECOGNITION
# --------------------------------------------------

@app.post("/api/speech/transcribe")
def transcribe(
    file: UploadFile = File(...),
    language: str = Form("en-IN")
):
    try:
        filename, audio_bytes = read_audio_file(file)

        result = transcribe_audio(
            audio_bytes=audio_bytes,
            filename=filename,
            language=language,
            content_type=file.content_type
        )

        return {
            "success": True,
            "message": "Speech transcribed successfully.",
            **result
        }

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to Gnani AI."
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        file.file.close()


# --------------------------------------------------
# 2. VOICE ENROLLMENT
# --------------------------------------------------

@app.post("/api/voice/enroll")
def enroll(
    user_id: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        filename, audio_bytes = read_audio_file(file)

        from services.voice_service import enroll_voice

        result = enroll_voice(
            user_id=user_id,
            audio_bytes=audio_bytes
        )

        return {
            "success": True,
            "feature": "voice_enrollment",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        file.file.close()


# --------------------------------------------------
# 3. VOICE VERIFICATION
# --------------------------------------------------

@app.post("/api/voice/verify")
def verify(
    user_id: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        filename, audio_bytes = read_audio_file(file)

        from services.voice_service import verify_voice

        result = verify_voice(
            user_id=user_id,
            audio_bytes=audio_bytes
        )

        return {
            "success": True,
            "feature": "voice_verification",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        file.file.close()


# --------------------------------------------------
# 4. AASIST ANTI-SPOOFING
# --------------------------------------------------

@app.post("/api/voice/anti-spoof")
def anti_spoof(
    file: UploadFile = File(...)
):
    try:
        filename, audio_bytes = read_audio_file(file)

        from services.aasist_service import analyze_audio

        result = analyze_audio(
            audio_bytes=audio_bytes,
            filename=filename
        )

        return {
            "success": True,
            "feature": "anti_spoofing",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        file.file.close()
