
import json
import tempfile
from pathlib import Path

import soundfile as sf
import torch

from speechbrain.inference.speaker import SpeakerRecognition

from database import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR.parent
    / "pretrained_models"
    / "spkrec-ecapa-voxceleb"
)

FFMPEG_PATH = Path(
    r"C:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
)

_model = None


def get_speaker_model():
    global _model

    if _model is None:
        _model = SpeakerRecognition.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb",
            savedir=str(MODEL_PATH),
            run_opts={"device": "cpu"}
        )

    return _model


def generate_embedding(audio_bytes):
    import subprocess

    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = Path(temp_dir) / "input_audio"
        wav_path = Path(temp_dir) / "converted.wav"

        input_path.write_bytes(audio_bytes)

        command = [
            str(FFMPEG_PATH),
            "-y",
            "-i", str(input_path),
            "-ac", "1",
            "-ar", "16000",
            "-c:a", "pcm_s16le",
            str(wav_path)
        ]

        subprocess.run(
            command,
            check=True,
            capture_output=True
        )

        audio_data, sample_rate = sf.read(
            str(wav_path),
            dtype="float32",
            always_2d=True
        )

        if sample_rate != 16000:
            raise ValueError("Audio must be converted to 16000 Hz.")

        if len(audio_data) < 16000:
            raise ValueError("Recording must be at least one second long.")

        waveform = torch.from_numpy(
            audio_data.T.copy()
        )

        model = get_speaker_model()

        with torch.no_grad():
            embedding = model.encode_batch(waveform)

        embedding = embedding.squeeze().cpu().tolist()

        return embedding


def enroll_voice(user_id, audio_bytes):
    if not user_id or not user_id.strip():
        raise ValueError("User ID is required.")

    embedding = generate_embedding(audio_bytes)

    embedding_json = json.dumps(embedding)

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO voice_profiles (user_id, voice_embedding)
            VALUES (?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET
                voice_embedding = excluded.voice_embedding,
                created_at = CURRENT_TIMESTAMP
            """,
            (user_id.strip(), embedding_json)
        )

        connection.commit()

    finally:
        connection.close()

    return {
        "user_id": user_id.strip(),
        "embedding_dimension": len(embedding),
        "message": "Voice enrolled successfully."
    }


def verify_voice(user_id, audio_bytes):
    import torch.nn.functional as F

    if not user_id or not user_id.strip():
        raise ValueError("User ID is required.")

    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT voice_embedding
            FROM voice_profiles
            WHERE user_id = ?
            """,
            (user_id.strip(),)
        ).fetchone()

    finally:
        connection.close()

    if row is None:
        raise ValueError("No enrolled voice found for this user.")

    # Generate embedding from the new recording
    new_embedding = generate_embedding(audio_bytes)

    # Load enrolled embedding
    import json

    stored_embedding = json.loads(row["voice_embedding"])

    # Convert embeddings into PyTorch tensors
    stored_tensor = torch.tensor(
        stored_embedding,
        dtype=torch.float32
    ).reshape(1, -1)

    new_tensor = torch.tensor(
        new_embedding,
        dtype=torch.float32
    ).reshape(1, -1)

    # Calculate cosine similarity
    similarity = F.cosine_similarity(
        stored_tensor,
        new_tensor
    ).item()

    return {
        "user_id": user_id.strip(),
        "similarity_score": round(similarity, 4),
        "message": "Voice comparison completed."
    }
