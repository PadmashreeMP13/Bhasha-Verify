
import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent

ECAPA_FILE = BASE_DIR / "voice_test_results.csv"
AASIST_FILE = BASE_DIR / "aasist_test_results.csv"

OUTPUT_CSV = BASE_DIR / "combined_evaluation_results.csv"
OUTPUT_REPORT = BASE_DIR / "evaluation_report.txt"

# Experimental threshold used in the earlier ECAPA evaluation.
ECAPA_THRESHOLD = 0.50


def read_csv(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def get_aasist_key(row):
    category = row["category"].strip().lower()
    filename = row["filename"].replace("/", "\\")
    parts = filename.split("\\")

    if category == "impostor":
        speaker_id = parts[-2]
        basename = parts[-1]
        return category, speaker_id, basename

    return category, "", parts[-1]


def get_ecapa_key(row):
    category = row["actual_class"].strip().lower()
    filename = Path(row["file"]).name

    if category == "impostor":
        return category, row["speaker_id"].strip(), filename

    return category, "", filename


def calculate_rate(numerator, denominator):
    if denominator == 0:
        return 0.0
    return numerator / denominator * 100


def main():
    ecapa_rows = read_csv(ECAPA_FILE)
    aasist_rows = read_csv(AASIST_FILE)

    ecapa_lookup = {
        get_ecapa_key(row): row
        for row in ecapa_rows
    }

    combined_rows = []

    for aasist in aasist_rows:
        category, speaker_id, filename = get_aasist_key(aasist)
        key = (category, speaker_id, filename)

        ecapa = ecapa_lookup.get(key)

        similarity = ""
        identity_result = "NOT_TESTED"
        combined_result = "NOT_EVALUATED"

        if ecapa is not None:
            similarity_value = float(ecapa["similarity_score"])
            similarity = f"{similarity_value:.4f}"

            identity_result = (
                "ACCEPTED"
                if similarity_value >= ECAPA_THRESHOLD
                else "REJECTED"
            )

            combined_result = (
                "ACCEPTED"
                if identity_result == "ACCEPTED"
                and aasist["predicted_label"].strip().upper() == "BONAFIDE"
                else "REJECTED"
            )

        combined_rows.append({
            "category": category,
            "speaker_id": speaker_id,
            "filename": filename,
            "ecapa_similarity": similarity,
            "ecapa_identity_result": identity_result,
            "aasist_prediction": aasist["predicted_label"].strip().upper(),
            "combined_result": combined_result
        })

    columns = [
        "category",
        "speaker_id",
        "filename",
        "ecapa_similarity",
        "ecapa_identity_result",
        "aasist_prediction",
        "combined_result"
    ]

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(combined_rows)

    # Group original and combined results by category.
    groups = defaultdict(list)

    for row in combined_rows:
        groups[row["category"]].append(row)

    report = []

    def add(line=""):
        report.append(line)
        print(line)

    add("=" * 55)
    add("BHASHA-VERIFY COMBINED MODEL EVALUATION")
    add("=" * 55)
    add(f"ECAPA experimental threshold: {ECAPA_THRESHOLD}")
    add(f"ECAPA records: {len(ecapa_rows)}")
    add(f"AASIST records: {len(aasist_rows)}")
    add(f"Combined records: {len(combined_rows)}")
    add()

    # ECAPA speaker verification metrics.
    genuine = [
        row for row in ecapa_rows
        if row["actual_class"].lower() == "genuine"
    ]

    impostors = [
        row for row in ecapa_rows
        if row["actual_class"].lower() == "impostor"
    ]

    genuine_accepted = sum(
        float(row["similarity_score"]) >= ECAPA_THRESHOLD
        for row in genuine
    )

    impostors_accepted = sum(
        float(row["similarity_score"]) >= ECAPA_THRESHOLD
        for row in impostors
    )

    add("1. ECAPA SPEAKER VERIFICATION")
    add("-" * 40)
    add(
        f"Genuine Acceptance Rate: "
        f"{calculate_rate(genuine_accepted, len(genuine)):.2f}% "
        f"({genuine_accepted}/{len(genuine)})"
    )
    add(
        f"False Rejection Rate: "
        f"{calculate_rate(len(genuine) - genuine_accepted, len(genuine)):.2f}%"
    )
    add(
        f"False Acceptance Rate (impostors): "
        f"{calculate_rate(impostors_accepted, len(impostors)):.2f}% "
        f"({impostors_accepted}/{len(impostors)})"
    )
    add()

    # AASIST metrics.
    add("2. AASIST ANTI-SPOOFING")
    add("-" * 40)

    for category in ["genuine", "impostor", "replay", "spoof"]:
        rows = groups.get(category, [])
        detected = sum(
            row["aasist_prediction"] == "SPOOF"
            for row in rows
        )

        add(
            f"{category.title()}: "
            f"{detected}/{len(rows)} classified as SPOOF "
            f"({calculate_rate(detected, len(rows)):.2f}%)"
        )

    add()

    # Combined model metrics on recordings with both model results.
    add("3. COMBINED ECAPA + AASIST DECISION")
    add("-" * 40)

    for category in ["genuine", "impostor", "replay"]:
        rows = [
            row for row in groups.get(category, [])
            if row["ecapa_identity_result"] != "NOT_TESTED"
        ]

        accepted = sum(
            row["combined_result"] == "ACCEPTED"
            for row in rows
        )

        add(
            f"{category.title()}: "
            f"{accepted}/{len(rows)} accepted by both models"
        )

    spoof_rows = groups.get("spoof", [])
    spoof_with_ecapa = sum(
        row["ecapa_identity_result"] != "NOT_TESTED"
        for row in spoof_rows
    )

    add()
    add("4. DATASET LIMITATIONS")
    add("-" * 40)
    add(f"Synthetic recordings: {len(spoof_rows)}")
    add(f"Synthetic recordings also tested with ECAPA: {spoof_with_ecapa}")
    add(
        "Synthetic combined evaluation: "
        "NOT AVAILABLE until ECAPA tests these recordings."
    )
    add(
        "All metrics are preliminary and based on a small dataset."
    )
    add(
        "AASIST bona fide probabilities are model scores, "
        "not calibrated security probabilities."
    )
    add(
        "AASIST classifies audio authenticity, not speaker identity."
    )
    add()
    add(f"Detailed CSV: {OUTPUT_CSV}")
    add(f"Text report: {OUTPUT_REPORT}")
    add("=" * 55)

    OUTPUT_REPORT.write_text(
        "\n".join(report),
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()
