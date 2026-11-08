
import csv
from pathlib import Path

from services.voice_service import verify_voice

BASE_DIR = Path(__file__).resolve().parent

GENUINE_DIR = BASE_DIR / "voice_samples" / "genuine"
IMPOSTOR_DIR = BASE_DIR / "voice_samples" / "impostor"
REPLAY_DIR = BASE_DIR / "voice_samples" / "replay"

USER_ID = "user_001"

OUTPUT_FILE = BASE_DIR / "voice_test_results.csv"

results = []


def test_folder(audio_files, actual_class, speaker_id):
    for audio_path in sorted(audio_files):
        print(f"\nTesting {actual_class}: {audio_path.name}")

        try:
            result = verify_voice(
                USER_ID,
                audio_path.read_bytes()
            )

            score = result["similarity_score"]

            results.append({
                "file": audio_path.name,
                "actual_class": actual_class,
                "speaker_id": speaker_id,
                "similarity_score": score
            })

            print("Similarity:", score)

        except Exception as error:
            print("Error:", error)


def test_genuine_samples():
    test_folder(
        GENUINE_DIR.glob("*.m4a"),
        "Genuine",
        USER_ID
    )


def test_impostor_samples():
    speaker_folders = sorted(
        folder for folder in IMPOSTOR_DIR.iterdir()
        if folder.is_dir()
    )

    for folder in speaker_folders:
        test_folder(
            folder.glob("*.m4a"),
            "Impostor",
            folder.name
        )


def test_replay_samples():
    test_folder(
        REPLAY_DIR.glob("*.m4a"),
        "Replay",
        "replay_samples"
    )


def save_results():
    if not results:
        print("\nNo recordings were successfully tested.")
        return

    fieldnames = [
        "file",
        "actual_class",
        "speaker_id",
        "similarity_score"
    ]

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    print("\nResults saved:", OUTPUT_FILE)


def print_summary():
    print("\n========== CATEGORY SUMMARY ==========")

    for category in ["Genuine", "Impostor", "Replay"]:
        scores = [
            row["similarity_score"]
            for row in results
            if row["actual_class"] == category
        ]

        if scores:
            print(f"\n{category}")
            print("Recordings:", len(scores))
            print("Average score:", round(sum(scores) / len(scores), 4))
            print("Lowest score:", round(min(scores), 4))
            print("Highest score:", round(max(scores), 4))


def main():
    if not all(
        folder.exists()
        for folder in [GENUINE_DIR, IMPOSTOR_DIR, REPLAY_DIR]
    ):
        print("One or more voice sample folders are missing.")
        return

    print("\n========== CONSOLIDATED VOICE TEST ==========")

    test_genuine_samples()
    test_impostor_samples()
    test_replay_samples()

    save_results()
    print_summary()

    print("\nTotal recordings tested:", len(results))


if __name__ == "__main__":
    main()
