"""
FastAPI dependency helpers — inject authenticated user into route handlers.
"""

from fastapi import Header, HTTPException, Depends
from services.auth_service import decode_access_token
import db.store as store


def get_current_user(authorization: str = Header(...)) -> dict:
    """
    Extracts and validates Bearer token from Authorization header.
    Returns the user dict from the in-memory store.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = authorization.removeprefix("Bearer ").strip()
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token invalid or expired")

    user_id = int(payload.get("sub", 0))
    user = store.users.get(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user
