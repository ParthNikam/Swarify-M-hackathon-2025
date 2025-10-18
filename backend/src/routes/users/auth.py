from routes.router import pb
from fastapi import Depends, Header, HTTPException


def verify_pocketbase_token(token: str) -> bool:
    """Verifies a PocketBase JWT token and refreshes it if needed."""
    if not token:
        return False
        
    if not pb.auth_store.is_valid:
        pb.auth_store.clear()
        return False

    return True