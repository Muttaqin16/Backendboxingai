from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional
from database import get_connection
import hashlib

router = APIRouter()


# ─── Schemas ────────────────────────────────────────────────────────────────

class UserUpdate(BaseModel):
    user_name: Optional[str] = None
    user_email: Optional[EmailStr] = None
    user_password: Optional[str] = None


# ─── Helper ─────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ─── Routes ─────────────────────────────────────────────────────────────────

@router.get("/")
def get_all_users():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT user_id, user_name, user_email FROM User")
        users = cursor.fetchall()
        return {"users": users}
    finally:
        cursor.close()
        conn.close()


@router.get("/{user_id}")
def get_user(user_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT user_id, user_name, user_email FROM User WHERE user_id = %s",
            (user_id,)
        )
        user = cursor.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return {"user": user}
    finally:
        cursor.close()
        conn.close()


@router.put("/{user_id}")
def update_user(user_id: int, payload: UserUpdate):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT user_id FROM User WHERE user_id = %s", (user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="User not found")

        fields, values = [], []

        if payload.user_name:
            fields.append("user_name = %s")
            values.append(payload.user_name)
        if payload.user_email:
            # Check email uniqueness (exclude current user)
            cursor.execute(
                "SELECT user_id FROM User WHERE user_email = %s AND user_id != %s",
                (payload.user_email, user_id)
            )
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="Email already in use")
            fields.append("user_email = %s")
            values.append(payload.user_email)
        if payload.user_password:
            fields.append("user_password = %s")
            values.append(hash_password(payload.user_password))

        if not fields:
            raise HTTPException(status_code=400, detail="No fields provided to update")

        values.append(user_id)
        cursor.execute(f"UPDATE User SET {', '.join(fields)} WHERE user_id = %s", values)
        conn.commit()
        return {"message": "User updated successfully"}
    finally:
        cursor.close()
        conn.close()


@router.delete("/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT user_id FROM User WHERE user_id = %s", (user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="User not found")

        cursor.execute("DELETE FROM User WHERE user_id = %s", (user_id,))
        conn.commit()
        return {"message": "User deleted successfully"}
    finally:
        cursor.close()
        conn.close()