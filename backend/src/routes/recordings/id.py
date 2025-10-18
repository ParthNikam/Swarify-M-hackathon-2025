from routes.router import router, pb
from fastapi import APIRouter, HTTPException


@router.get("/recordings/{recording_id}")
async def get_recording(recording_id: str):
    try:
        record = pb.collection("recordings").get_one(recording_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Recording not found")

    # Build file URLs
    file_url = None
    if record.recording:
        file_url = pb.get_file_url(record, record.recording)

    # graphs = record.get("graphs", {})

    return {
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
        "updated": record.updated
    }
