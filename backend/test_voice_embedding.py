
import subprocess
import tempfile
from pathlib import Path
import torch
import soundfile as sf

from speechbrain.inference.speaker import SpeakerRecognition


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

AUDIO_FILE = PROJECT_ROOT / "backend" / "bhasha_test.m4a"

FFMPEG_PATH = r"C:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"

MODEL_PATH = (
    PROJECT_ROOT
    / "pretrained_models"
    / "spkrec-ecapa-voxceleb"
)


def generate_embedding():

    print("\nLoading ECAPA-TDNN model...")

    model = SpeakerRecognition.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir=str(MODEL_PATH),
        run_opts={"device": "cpu"}
    )

    print("Model loaded successfully!")

    if not AUDIO_FILE.exists():
        raise FileNotFoundError(
            f"Test audio not found: {AUDIO_FILE}"
        )

    print("\nConverting test audio to WAV...")

    with tempfile.TemporaryDirectory() as temp_dir:

        wav_path = Path(temp_dir) / "test_voice.wav"

        conversion = subprocess.run(
            [
                FFMPEG_PATH,
                "-y",
                "-i", str(AUDIO_FILE),
                "-vn",
                "-ac", "1",
                "-ar", "16000",
                "-c:a", "pcm_s16le",
                str(wav_path)
            ],
            capture_output=True,
            text=True
        )

        if conversion.returncode != 0:
            raise RuntimeError(conversion.stderr[-1500:])

        print("Audio converted successfully!")

        audio_data, sample_rate = sf.read(
    str(wav_path),
    dtype="float32",
    always_2d=True
)

# Convert audio into PyTorch format: channels x samples
        waveform = torch.from_numpy(audio_data.T.copy())



        if sample_rate != 16000:
            raise ValueError(
                f"Expected 16000 Hz, got {sample_rate}"
            )

        # Ensure mono audio
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        print("\nGenerating speaker embedding...")

        with torch.no_grad():
            embedding = model.encode_batch(waveform)

        print("\n========== RESULTS ==========")
        print("Audio sample rate:", sample_rate)
        print("Audio duration:", round(waveform.shape[1] / sample_rate, 2), "seconds")
        print("Embedding shape:", tuple(embedding.shape))
        print("Embedding dimension:", embedding.shape[-1])
        print("Embedding generated successfully!")
        print("=============================")


if __name__ == "__main__":
    generate_embedding()
