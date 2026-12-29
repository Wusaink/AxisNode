
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path
import sqlite3
from datetime import datetime

APP_NAME = "AxisNode"
VERSION = "0.2.0"

app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="Hybrid AI Core"
)

DB_PATH = Path(__file__).parent / "axisnode.db"


def database():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with database() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


initialize_database()


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    message: str
    response: str
    engine: str
    status: str


@app.get("/")
def home():
    return {
        "name": APP_NAME,
        "version": VERSION,
        "status": "online"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "core": "ready",
        "memory": "ready",
        "local_model": "not_configured",
        "cloud_model": "not_configured"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    response = (
        "O núcleo da AxisNode recebeu sua mensagem. "
        "Os motores de inteligência ainda precisam ser integrados."
    )

    with database() as db:
        db.execute(
            """
            INSERT INTO conversations
            (message, response, created_at)
            VALUES (?, ?, ?)
            """,
            (message, response, datetime.utcnow().isoformat())
        )

    return ChatResponse(
        message=message,
        response=response,
        engine="core",
        status="awaiting_model"
    )


@app.get("/memory")
def get_memory():
    with database() as db:
        rows = db.execute(
            """
            SELECT id, message, response, created_at
            FROM conversations
            ORDER BY id DESC
            LIMIT 50
            """
        ).fetchall()

    return {"conversations": [dict(row) for row in rows]}


@app.delete("/memory")
def clear_memory():
    with database() as db:
        db.execute("DELETE FROM conversations")

    return {"status": "memory_cleared"}
