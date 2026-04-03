from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    token: str
    user: dict


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str = "user"
