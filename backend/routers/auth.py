"""
Auth router: /api/auth/login, /register, /logout, /me
"""

from fastapi import APIRouter, HTTPException, Depends
from models.auth import LoginRequest, RegisterRequest, TokenResponse
from services.auth_service import verify_password, hash_password, create_access_token
from dependencies import get_current_user
import db.store as store

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest):
    user = next((u for u in store.users.values() if u["email"] == body.email), None)
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(user["id"]), "role": user["role"]})
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
        },
    }


@router.post("/register")
def register(body: RegisterRequest):
    if any(u["email"] == body.email for u in store.users.values()):
        raise HTTPException(status_code=409, detail="Email already registered")

    uid = store.next_id("users")
    from datetime import datetime
    store.users[uid] = {
        "id": uid,
        "name": body.name,
        "email": body.email,
        "password_hash": hash_password(body.password),
        "role": "user",
        "created_at": datetime.utcnow().isoformat(),
    }
    token = create_access_token({"sub": str(uid), "role": "user"})
    return {"token": token, "user": {"id": uid, "name": body.name, "email": body.email, "role": "user"}}


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "role": current_user["role"],
    }


@router.post("/logout")
def logout(current_user: dict = Depends(get_current_user)):
    # JWT is stateless; client drops the token.
    return {"ok": True}
