from routes.router import router, pb
from fastapi import Query, HTTPException

@router.get("/recordings/all")
async def get_all_recordings(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Records per page")
):
    try:
        records = pb.collection("recordings").get_list(page=page, per_page=per_page)

        results = []
        for r in records.items:
            file_url = None
            if r.recording:
                file_url = pb.get_file_url(r, r.recording)

            results.append({
                "id": r.id,
                "title": r.title,
                "raga": r.raga,
                "bpm": r.bpm,
                # "user": r.user,
                "file_url": file_url,
                "gradient_colors": r.gradient_colors,
                "tags": r.tags,
                "created": r.created,
                "updated": r.updated
            })

        return {
            "page": page,
            "per_page": per_page,
            "total": records.total_items,
            "total_pages": records.total_pages,
            "items": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))