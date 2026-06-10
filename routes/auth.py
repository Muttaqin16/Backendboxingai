from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from database import get_connection
import hashlib
import secrets

router = APIRouter()


# ─── Schemas ────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    user_name: str
    user_email: EmailStr
    user_password: str


class LoginRequest(BaseModel):
    user_email: EmailStr
    user_password: str


class LogoutRequest(BaseModel):
    user_id: int


# ─── Helper ─────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def generate_token() -> str:
    return secrets.token_hex(32)


# ─── Routes ─────────────────────────────────────────────────────────────────

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check email already exists
        cursor.execute("SELECT user_id FROM User WHERE user_email = %s", (payload.user_email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email already registered")

        hashed = hash_password(payload.user_password)
        cursor.execute(
            "INSERT INTO User (user_name, user_email, user_password) VALUES (%s, %s, %s)",
            (payload.user_name, payload.user_email, hashed)
        )
        conn.commit()
        return {"message": "User registered successfully", "user_id": cursor.lastrowid}
    finally:
        cursor.close()
        conn.close()


@router.post("/login")
def login(payload: LoginRequest):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        hashed = hash_password(payload.user_password)
        cursor.execute(
            "SELECT * FROM User WHERE user_email = %s AND user_password = %s",
            (payload.user_email, hashed)
        )
        user = cursor.fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        token = generate_token()
        cursor.execute("UPDATE User SET token = %s WHERE user_id = %s", (token, user["user_id"]))
        conn.commit()

        return {
            "message": "Login successful",
            "token": token,
            "user": {
                "user_id": user["user_id"],
                "user_name": user["user_name"],
                "user_email": user["user_email"]
            }
        }
    finally:
        cursor.close()
        conn.close()


@router.post("/logout")
def logout(payload: LogoutRequest):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT user_id FROM User WHERE user_id = %s", (payload.user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="User not found")

        cursor.execute("UPDATE User SET token = NULL WHERE user_id = %s", (payload.user_id,))
        conn.commit()
        return {"message": "Logout successful"}
    finally:
        cursor.close()
        conn.close()