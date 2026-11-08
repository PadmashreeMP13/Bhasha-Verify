
from pathlib import Path

from services.voice_service import verify_voice

BASE_DIR = Path(__file__).resolve().parent


audio_path = BASE_DIR / "same_speaker_3.m4a"
audio_bytes = audio_path.read_bytes()

result = verify_voice(
    user_id="user_001",
    audio_bytes=audio_bytes
)

print("\n========== VERIFICATION RESULTS ==========")
print("User ID:", result["user_id"])
print("Similarity score:", result["similarity_score"])
print("Message:", result["message"])
