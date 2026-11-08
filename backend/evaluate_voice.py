
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "voice_test_results.csv"
OUTPUT_FILE = BASE_DIR / "threshold_analysis.csv"

THRESHOLD = 0.50


def load_results():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Run test_batch_verification.py first."
        )

    results = []

    with INPUT_FILE.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            results.append({
                "file": row["file"],
                "actual_class": row["actual_class"].strip().lower(),
                "speaker_id": row["speaker_id"],
                "score": float(row["similarity_score"])
            })

    if not results:
        raise ValueError("No test results found.")

    return results


def calculate_metrics(results, threshold):
    genuine = [
        item for item in results
        if item["actual_class"] == "genuine"
    ]

    impostor = [
        item for item in results
        if item["actual_class"] == "impostor"
    ]

    replay = [
        item for item in results
        if item["actual_class"] == "replay"
    ]

    genuine_accepted = sum(
        item["score"] >= threshold
        for item in genuine
    )

    impostor_accepted = sum(
        item["score"] >= threshold
        for item in impostor
    )

    replay_accepted = sum(
        item["score"] >= threshold
        for item in replay
    )

    gar = (
        genuine_accepted / len(genuine) * 100
        if genuine else None
    )

    frr = (
        (len(genuine) - genuine_accepted) / len(genuine) * 100
        if genuine else None
    )

    far = (
        impostor_accepted / len(impostor) * 100
        if impostor else None
    )

    replay_rejection = (
        (len(replay) - replay_accepted) / len(replay) * 100
        if replay else None
    )

    return {
        "threshold": threshold,
        "GAR": gar,
        "FAR": far,
        "FRR": frr,
        "replay_acceptance": (
            replay_accepted / len(replay) * 100
            if replay else None
        ),
        "replay_rejection": replay_rejection,
        "genuine_accepted": genuine_accepted,
        "impostor_accepted": impostor_accepted,
        "replay_accepted": replay_accepted
    }


def print_percentage(value):
    return "N/A" if value is None else f"{value:.2f}%"


def print_report(results):
    metrics = calculate_metrics(results, THRESHOLD)

    print("\n========== CONSOLIDATED EVALUATION ==========")
    print("Experimental threshold:", THRESHOLD)

    print("\nTotal recordings:", len(results))

    for category in ["genuine", "impostor", "replay"]:
        count = sum(
            item["actual_class"] == category
            for item in results
        )
        print(f"{category.capitalize()} recordings: {count}")

    print("\n========== PERFORMANCE METRICS ==========")

    print(
        "Genuine Acceptance Rate (GAR):",
        print_percentage(metrics["GAR"])
    )

    print(
        "False Rejection Rate (FRR):",
        print_percentage(metrics["FRR"])
    )

    print(
        "False Acceptance Rate (FAR):",
        print_percentage(metrics["FAR"])
    )

    print(
        "Replay Acceptance Rate:",
        print_percentage(metrics["replay_acceptance"])
    )

    print(
        "Replay Rejection Rate:",
        print_percentage(metrics["replay_rejection"])
    )

    print("\n========== ACCEPTED RECORDINGS ==========")

    print("Genuine accepted:", metrics["genuine_accepted"])
    print("Impostor accepted:", metrics["impostor_accepted"])
    print("Replay accepted:", metrics["replay_accepted"])


def save_threshold_analysis(results):
    thresholds = [
        0.30, 0.35, 0.40, 0.45,
        0.50, 0.55, 0.60, 0.65, 0.70, 0.75
    ]

    fields = [
        "threshold",
        "GAR",
        "FAR",
        "FRR",
        "replay_acceptance",
        "replay_rejection",
        "genuine_accepted",
        "impostor_accepted",
        "replay_accepted"
    ]

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()

        for threshold in thresholds:
            metrics = calculate_metrics(results, threshold)

            writer.writerow({
                key: (
                    round(value, 2)
                    if isinstance(value, float)
                    else value
                )
                for key, value in metrics.items()
            })

    print("\nThreshold analysis saved:", OUTPUT_FILE)


def main():
    results = load_results()

    categories = {
        item["actual_class"] for item in results
    }

    required = {"genuine", "impostor", "replay"}

    if not required.issubset(categories):
        raise ValueError(
            "Results must contain genuine, impostor and replay samples."
        )

    print_report(results)
    save_threshold_analysis(results)

    print(
        "\nNOTE: These are preliminary experimental results. "
        "They do not establish production security or "
        "reliable replay-attack detection."
    )


if __name__ == "__main__":
    main()
