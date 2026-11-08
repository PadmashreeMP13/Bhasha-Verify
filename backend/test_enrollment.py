
from pathlib import Path

from services.voice_service import enroll_voice

BASE_DIR = Path(__file__).resolve().parent

# Use your existing test recording
audio_path = BASE_DIR / "bhasha_test.m4a"

if not audio_path.exists():
    raise FileNotFoundError(
        f"Test audio not found: {audio_path}"
    )

audio_bytes = audio_path.read_bytes()

result = enroll_voice(
    user_id="user_001",
    audio_bytes=audio_bytes
)

print("\n========== ENROLLMENT RESULTS ==========")
print("User ID:", result["user_id"])
print("Embedding dimension:", result["embedding_dimension"])
print("Message:", result["message"])
