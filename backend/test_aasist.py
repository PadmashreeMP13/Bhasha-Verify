
import csv
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR
    / "anti_spoofing"
    / "aasist_model"
    / "aasist.onnx"
)

SAMPLES_DIR = BASE_DIR / "voice_samples"

OUTPUT_CSV = BASE_DIR / "aasist_test_results.csv"

FFMPEG_PATH = Path(
    r"C:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
)

SAMPLE_RATE = 16000
REQUIRED_SAMPLES = 64600

AUDIO_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".ogg",
    ".flac", ".aac", ".webm"
}


# --------------------------------------------------
# LOAD MODEL
# --------------------------------------------------

print("\n========== AASIST ANTI-SPOOFING TEST ==========\n")

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

if not FFMPEG_PATH.exists():
    raise FileNotFoundError(f"FFmpeg not found: {FFMPEG_PATH}")

session = ort.InferenceSession(
    str(MODEL_PATH),
    providers=["CPUExecutionProvider"]
)

print("AASIST model loaded successfully!")
print("Execution provider:", session.get_providers())


# --------------------------------------------------
# AUDIO PREPROCESSING
# --------------------------------------------------

def prepare_audio(audio_path):

    temp_file = tempfile.NamedTemporaryFile(
        suffix=".wav",
        delete=False
    )

    temp_path = Path(temp_file.name)
    temp_file.close()

    try:
        command = [
            str(FFMPEG_PATH),
            "-y",
            "-i", str(audio_path),
            "-ac", "1",
            "-ar", str(SAMPLE_RATE),
            "-c:a", "pcm_f32le",
            str(temp_path)
        ]

        subprocess.run(
            command,
            capture_output=True,
            check=True
        )

        audio, sample_rate = sf.read(
            str(temp_path),
            dtype="float32"
        )

        if sample_rate != SAMPLE_RATE:
            raise ValueError(
                f"Unexpected sample rate: {sample_rate}"
            )

        audio = np.asarray(audio, dtype=np.float32)

        # Deterministic first 64,600-sample window.
        if len(audio) > REQUIRED_SAMPLES:
            audio = audio[:REQUIRED_SAMPLES]

        # Zero-pad shorter recordings.
        elif len(audio) < REQUIRED_SAMPLES:
            audio = np.pad(
                audio,
                (0, REQUIRED_SAMPLES - len(audio)),
                mode="constant"
            )

        return audio

    finally:
        if temp_path.exists():
            temp_path.unlink()


# --------------------------------------------------
# AASIST INFERENCE
# --------------------------------------------------

def predict_audio(audio):

    waveform = audio.reshape(1, REQUIRED_SAMPLES)

    logits = session.run(
        ["logits"],
        {"wav": waveform}
    )[0]

    # AASIST output convention:
    # Column 0 = Spoof
    # Column 1 = Bona fide (real speech)

    spoof_logit = float(logits[0, 0])
    bonafide_logit = float(logits[0, 1])

    # Stable softmax.
    shifted = logits[0] - np.max(logits[0])
    probabilities = np.exp(shifted)
    probabilities = probabilities / np.sum(probabilities)

    spoof_probability = float(probabilities[0])
    bonafide_probability = float(probabilities[1])

    predicted_label = (
        "BONAFIDE"
        if bonafide_logit > spoof_logit
        else "SPOOF"
    )

    return {
        "spoof_logit": spoof_logit,
        "bonafide_logit": bonafide_logit,
        "spoof_probability": spoof_probability,
        "bonafide_probability": bonafide_probability,
        "predicted_label": predicted_label
    }


# --------------------------------------------------
# TEST ALL RECORDINGS
# --------------------------------------------------

categories = ["genuine", "impostor", "replay", "spoof"]

results = []

for category in categories:

    category_path = SAMPLES_DIR / category

    if not category_path.exists():
        print(f"\nWARNING: Missing folder: {category_path}")
        continue

    audio_files = sorted(
        file
        for file in category_path.rglob("*")
        if file.is_file()
        and file.suffix.lower() in AUDIO_EXTENSIONS
    )

    print(f"\n========== {category.upper()} ==========")

    for audio_file in audio_files:

        print(f"\nTesting: {audio_file.relative_to(SAMPLES_DIR)}")

        try:
            audio = prepare_audio(audio_file)

            prediction = predict_audio(audio)

            result = {
                "category": category,
                "filename": str(
                    audio_file.relative_to(SAMPLES_DIR)
                ),
                "spoof_logit": prediction["spoof_logit"],
                "bonafide_logit": prediction["bonafide_logit"],
                "spoof_probability": prediction["spoof_probability"],
                "bonafide_probability": prediction["bonafide_probability"],
                "predicted_label": prediction["predicted_label"],
                "status": "SUCCESS"
            }

            results.append(result)

            print(
                f"Spoof logit: {prediction['spoof_logit']:.4f}"
            )

            print(
                f"Bona fide logit: {prediction['bonafide_logit']:.4f}"
            )

            print(
                f"Bona fide probability: "
                f"{prediction['bonafide_probability']:.4f}"
            )

            print(
                f"Prediction: {prediction['predicted_label']}"
            )

        except Exception as error:

            print("ERROR:", error)

            results.append({
                "category": category,
                "filename": str(
                    audio_file.relative_to(SAMPLES_DIR)
                ),
                "spoof_logit": "",
                "bonafide_logit": "",
                "spoof_probability": "",
                "bonafide_probability": "",
                "predicted_label": "",
                "status": f"FAILED: {error}"
            })


# --------------------------------------------------
# SAVE RESULTS TO CSV
# --------------------------------------------------

fieldnames = [
    "category",
    "filename",
    "spoof_logit",
    "bonafide_logit",
    "spoof_probability",
    "bonafide_probability",
    "predicted_label",
    "status"
]

with open(
    OUTPUT_CSV,
    "w",
    newline="",
    encoding="utf-8"
) as csv_file:

    writer = csv.DictWriter(
        csv_file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(results)


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\n========== TEST SUMMARY ==========\n")

for category in categories:

    category_results = [
        result
        for result in results
        if result["category"] == category
        and result["status"] == "SUCCESS"
    ]

    print(
        f"{category.capitalize()}: "
        f"{len(category_results)} recordings tested"
    )

print("\nTotal successful recordings:",
      sum(r["status"] == "SUCCESS" for r in results))

print("Total failed recordings:",
      sum(r["status"] != "SUCCESS" for r in results))

print("\nCSV saved at:")
print(OUTPUT_CSV)

print("\nAASIST testing completed!")
