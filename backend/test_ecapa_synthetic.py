
import csv
from pathlib import Path

from services.voice_service import verify_voice

BASE_DIR = Path(__file__).resolve().parent

SPOOF_DIR = BASE_DIR / "voice_samples" / "spoof"
OUTPUT_FILE = BASE_DIR / "synthetic_ecapa_results.csv"

USER_ID = "user_001"


def main():
    audio_files = sorted(SPOOF_DIR.glob("*.mp3"))

    if not audio_files:
        print("No synthetic MP3 files found!")
        return

    results = []

    print("\n========== ECAPA SYNTHETIC VOICE TEST ==========")

    for audio_path in audio_files:
        print(f"\nTesting: {audio_path.name}")

        try:
            with open(audio_path, "rb") as audio:
                audio_bytes = audio.read()

            result = verify_voice(USER_ID, audio_bytes)

            if isinstance(result, dict):
                score = result.get("similarity_score")
            else:
                score = result

            if score is None:
                raise ValueError(
                    f"Similarity score missing. Returned: {result}"
                )

            score = float(score)

            prediction = (
                "ACCEPTED"
                if score >= 0.50
                else "REJECTED"
            )

            print(f"Similarity: {score:.4f}")
            print(f"Experimental ECAPA result: {prediction}")

            results.append({
                "filename": audio_path.name,
                "similarity_score": round(score, 4),
                "prediction": prediction,
                "status": "SUCCESS"
            })

        except Exception as error:
            print(f"ERROR: {error}")

            results.append({
                "filename": audio_path.name,
                "similarity_score": "",
                "prediction": "ERROR",
                "status": str(error)
            })

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "filename",
                "similarity_score",
                "prediction",
                "status"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    successful = [
        row for row in results
        if row["status"] == "SUCCESS"
    ]

    accepted = sum(
        row["prediction"] == "ACCEPTED"
        for row in successful
    )

    rejected = sum(
        row["prediction"] == "REJECTED"
        for row in successful
    )

    print("\n========== SUMMARY ==========")
    print(f"Total recordings: {len(audio_files)}")
    print(f"Successful tests: {len(successful)}")
    print(f"Accepted: {accepted}")
    print(f"Rejected: {rejected}")
    print(f"Results saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
