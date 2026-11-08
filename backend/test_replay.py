from pathlib import Path
from services.voice_service import verify_voice

BASE_DIR = Path(__file__).resolve().parent

REPLAY_DIR = BASE_DIR / "voice_samples" / "replay"
USER_ID = "user_001"

replay_files = sorted(REPLAY_DIR.glob("*.m4a"))

if not replay_files:
    print("No replay recordings found!")
    raise SystemExit(1)

print("\n========== REPLAY ATTACK TEST ==========")

for audio_path in replay_files:
    print(f"\nTesting: {audio_path.name}")

    try:
        result = verify_voice(
            user_id=USER_ID,
            audio_bytes=audio_path.read_bytes()
        )

        score = result["similarity_score"]

        print("Similarity score:", score)

        if score >= 0.50:
            print("Result: ACCEPTED")
            print("Warning: Replay recording passed speaker comparison.")
        else:
            print("Result: REJECTED")
            print("Replay recording did not pass speaker comparison.")

    except Exception as error:
        print("Error:", error)

print("\n========== TEST COMPLETED ==========")