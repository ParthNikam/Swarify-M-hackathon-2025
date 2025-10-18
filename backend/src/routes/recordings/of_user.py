from routes.router import router, pb
from fastapi import APIRouter, HTTPException


@router.get("/recordings_of_user/{user_id}")
async def get_recording_of_user(user_id: str):
    try:
        user = pb.collection("users").get_one(user_id)
    except Exception:
        raise HTTPException(status_code=404, detail="User not found")

    recordings = pb.collection("recordings").get_full_list(100)

    data = []

    for record in recordings:
        if record.user == user_id:
            file_url = None
            if record.recording:
                file_url = pb.get_file_url(record, record.recording)

            data.append(
                {
                    "id": record.id,
                    "title": record.title,
                    "raga": record.raga,
                    "bpm": record.bpm,
                    "file_url": file_url,
                    "graphs": {
                        "pitch_graph": pb.get_file_url(record, record.pitch_graph),
                        "spectogram": pb.get_file_url(record, record.spectogram),
                    },
                    "swar_lipi": record.swar_lipi,
                    "tags": record.tags,
                    "gradient_colors": record.gradient_colors,
                    "created": record.created,
                    "updated": record.updated,
                }
            )

    return data
