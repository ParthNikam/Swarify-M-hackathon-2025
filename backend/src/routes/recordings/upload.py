from pydantic import BaseModel
from routes.router import router, pb
from fastapi import UploadFile, File, Form, Depends, HTTPException
import shutil
import uuid
from pathlib import Path
from datetime import datetime

# from routes.recordings.model.swara_prediction import predict_on_file

from pocketbase.client import FileUpload
from pydub import AudioSegment
import random
import librosa
from functions.spectrogram import create_spectrogram
from functions.pitch import create_pitch_curve

TEMP_DIR = Path("temp_uploads")
TEMP_DIR.mkdir(exist_ok=True)


def get_random_pastel_color() -> str:
    """
    Generate a random pastel RGB color as a string, e.g. 'rgb(200, 150, 220)'
    Pastel colors have high values (128-255) for a lighter look.
    """
    r = random.randint(128, 255)
    g = random.randint(128, 255)
    b = random.randint(128, 255)
    return f"rgb({r}, {g}, {b})"


# # TODO: REPALCE ANALYZE FUNCTION
# def analyze_audio(file_path: Path):
#     raga = "Kalyani"
#     tempo = 72
#     graphs = {
#         "spectrogram": "...",
#         "pitch_distribution": "...",
#     }

#     return raga, tempo, graphs


class UploadModel(BaseModel):
    audio_file: UploadFile
    user_id: str


@router.post("/recordings/upload")
async def upload_recording(
    audio_file: UploadFile = File(...), user_id: str = Form(...)
):
    unique_filename = f"{uuid.uuid4()}_{audio_file.filename}"
    temp_path = TEMP_DIR / unique_filename

    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(audio_file.file, buffer)

    y, sr = librosa.load(temp_path)
    duration = librosa.get_duration(y=y, sr=sr)
    ext = str(temp_path).split(".")[-1]

    file = FileUpload(f"audio.{ext}", audio_file.file, f"audio/{ext}")

    spec = FileUpload(f"spec.png", create_spectrogram(temp_path), f"image/png")
    pitch = FileUpload("pitch.png", create_pitch_curve(temp_path), f"image/png")

    file_record = pb.collection("recordings").create(
        {
            "user": user_id,
            "raga": "kalyani",
            "recording": file,
            # "swar_lipi": f"{'prediction': {prediction}}",
            "bpm": 30,
            "time": duration,
            "spectogram": spec,
            "pitch_graph": pitch,
            "tags": "['tag1', 'tag2']",
            "gradient_colors": [
                get_random_pastel_color(),
                get_random_pastel_color(),
                get_random_pastel_color(),
            ],
        }
    )

    return {
        "message": "Record created successfully",
        "data": {
            "id": file_record.id,
            # "user_id": user_id,
            "title": "audio.wav",
            "raga": "Mayamalavagowli",
            "tempo": 50,
            # "graphs": graphs,
            "created": file_record.created,
        },
    }
