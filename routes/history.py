from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from database import get_connection

router = APIRouter()


# ─── Schemas ────────────────────────────────────────────────────────────────

class HistoryCreate(BaseModel):
    user_id: int
    prediction_name: str
    prediction: str


class HistoryUpdate(BaseModel):
    prediction_name: Optional[str] = None
    prediction: Optional[str] = None


# ─── Routes ─────────────────────────────────────────────────────────────────

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_history(payload: HistoryCreate):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Validate user exists
        cursor.execute("SELECT user_id FROM User WHERE user_id = %s", (payload.user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="User not found")

        cursor.execute(
            "INSERT INTO History (user_id, prediction_name, prediction) VALUES (%s, %s, %s)",
            (payload.user_id, payload.prediction_name, payload.prediction)
        )
        conn.commit()
        return {
            "message": "History created successfully",
            "history_id": cursor.lastrowid
        }
    finally:
        cursor.close()
        conn.close()


@router.get("/")
def get_all_history():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT h.history_id, h.prediction_name, h.prediction, h.date,
                   u.user_id, u.user_name
            FROM History h
            JOIN User u ON h.user_id = u.user_id
            ORDER BY h.date DESC
        """)
        histories = cursor.fetchall()
        return {"histories": histories}
    finally:
        cursor.close()
        conn.close()


@router.get("/user/{user_id}")
def get_history_by_user(user_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT user_id FROM User WHERE user_id = %s", (user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="User not found")

        cursor.execute(
            "SELECT * FROM History WHERE user_id = %s ORDER BY date DESC",
            (user_id,)
        )
        histories = cursor.fetchall()
        return {"user_id": user_id, "histories": histories}
    finally:
        cursor.close()
        conn.close()


@router.get("/{history_id}")
def get_history(history_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT * FROM History WHERE history_id = %s",
            (history_id,)
        )
        history = cursor.fetchone()
        if not history:
            raise HTTPException(status_code=404, detail="History not found")
        return {"history": history}
    finally:
        cursor.close()
        conn.close()


@router.put("/{history_id}")
def update_history(history_id: int, payload: HistoryUpdate):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT history_id FROM History WHERE history_id = %s", (history_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="History not found")

        fields, values = [], []

        if payload.prediction_name:
            fields.append("prediction_name = %s")
            values.append(payload.prediction_name)
        if payload.prediction:
            fields.append("prediction = %s")
            values.append(payload.prediction)

        if not fields:
            raise HTTPException(status_code=400, detail="No fields provided to update")

        values.append(history_id)
        cursor.execute(f"UPDATE History SET {', '.join(fields)} WHERE history_id = %s", values)
        conn.commit()
        return {"message": "History updated successfully"}
    finally:
        cursor.close()
        conn.close()


@router.delete("/{history_id}", status_code=status.HTTP_200_OK)
def delete_history(history_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT history_id FROM History WHERE history_id = %s", (history_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="History not found")

        cursor.execute("DELETE FROM History WHERE history_id = %s", (history_id,))
        conn.commit()
        return {"message": "History deleted successfully"}
    finally:
        cursor.close()
        conn.close()