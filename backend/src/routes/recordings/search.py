from routes.router import router, pb
from fastapi import Query, HTTPException

@router.get("/recordings/search")
async def search_recordings(
    q: str = Query(..., description="Search query"),
    type: str = Query(..., description="raga | recording | user"),
):
    results = []

    if type == "raga":
        filter_str = f'raga~"{q}"'
        records = pb.collection("recordings").get_full_list(filter=filter_str)
        results = [
            {
                "id": r["id"],
                "title": r.get("title"),
                "raga": r.get("raga"),
                "user": r.get("user"),
            }
            for r in records
        ]

    elif type == "recording":
        filter_str = f'title~"{q}"'
        records = pb.collection("recordings").get_full_list(filter=filter_str)
        results = [
            {
                "id": r["id"],
                "title": r.get("title"),
                "raga": r.get("raga"),
                "user": r.get("user"),
            }
            for r in records
        ]

    elif type == "user":
        # First, find users matching q
        users = pb.collection("users").get_full_list(filter=f'name~"{q}" || email~"{q}"')
        user_ids = [u["id"] for u in users]
        if not user_ids:
            results = []
        else:
            filter_str = " || ".join([f'user="{uid}"' for uid in user_ids])
            records = pb.collection("recordings").get_full_list(filter=filter_str)
            results = [
                {
                    "id": r["id"],
                    "title": r.get("title"),
                    "raga": r.get("raga"),
                    "user": r.get("user"),
                }
                for r in records
            ]

    else:
        raise HTTPException(status_code=400, detail="Invalid type. Must be raga | recording | user")

    return {"results": results}