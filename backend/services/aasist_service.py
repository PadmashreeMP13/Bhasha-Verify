import subprocess
import tempfile
from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR
    / "anti_spoofing"
    / "aasist_model"
    / "aasist.onnx"
)

FFMPEG_PATH = Path(
    r"C:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
)

SAMPLE_RATE = 16000
REQUIRED_SAMPLES = 64600

_session = None


def get_aasist_session():
    global _session

    if _session is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"AASIST model not found: {MODEL_PATH}"
            )

        if not FFMPEG_PATH.exists():
            raise FileNotFoundError(
                f"FFmpeg not found: {FFMPEG_PATH}"
            )

        _session = ort.InferenceSession(
            str(MODEL_PATH),
            providers=["CPUExecutionProvider"]
        )

    return _session


def prepare_audio_bytes(audio_bytes, filename="recording.wav"):
    if not audio_bytes:
        raise ValueError("Uploaded audio is empty.")

    suffix = Path(filename).suffix.lower()

    if not suffix or len(suffix) > 10:
        suffix = ".wav"

    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = Path(temp_dir) / f"input{suffix}"
        wav_path = Path(temp_dir) / "converted.wav"

        input_path.write_bytes(audio_bytes)

        command = [
            str(FFMPEG_PATH),
            "-y",
            "-i", str(input_path),
            "-ac", "1",
            "-ar", str(SAMPLE_RATE),
            "-c:a", "pcm_f32le",
            str(wav_path)
        ]

        try:
            subprocess.run(
                command,
                capture_output=True,
                check=True
            )
        except subprocess.CalledProcessError as error:
            raise ValueError(
                "Could not convert the uploaded audio."
            ) from error

        audio, sample_rate = sf.read(
            str(wav_path),
            dtype="float32"
        )

        if sample_rate != SAMPLE_RATE:
            raise ValueError(
                f"Unexpected sample rate: {sample_rate}"
            )

        audio = np.asarray(audio, dtype=np.float32)

        if audio.ndim != 1:
            raise ValueError(
                "Audio must be mono after conversion."
            )

        if len(audio) == 0:
            raise ValueError("No audio samples found.")

        if len(audio) > REQUIRED_SAMPLES:
            audio = audio[:REQUIRED_SAMPLES]

        elif len(audio) < REQUIRED_SAMPLES:
            audio = np.pad(
                audio,
                (0, REQUIRED_SAMPLES - len(audio)),
                mode="constant"
            )

        return audio


def predict_audio(audio):
    session = get_aasist_session()

    waveform = np.asarray(
        audio,
        dtype=np.float32
    ).reshape(1, REQUIRED_SAMPLES)

    logits = session.run(
        ["logits"],
        {"wav": waveform}
    )[0]

    spoof_logit = float(logits[0, 0])
    bonafide_logit = float(logits[0, 1])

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
        "spoof_probability": round(spoof_probability, 4),
        "bonafide_probability": round(bonafide_probability, 4),
        "predicted_label": predicted_label
    }


def analyze_audio(audio_bytes, filename="recording.wav"):
    audio = prepare_audio_bytes(
        audio_bytes,
        filename
    )

    return predict_audio(audio)