
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

APP_NAME = "AxisNode"
VERSION = "0.3.0"

app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="AxisNode AI Core"
)

DB_PATH = Path(__file__).parent / "axisnode.db"

MODEL_URL = os.getenv(
    "AI_API_URL",
    "https://api.openai.com/v1/chat/completions"
)

MODEL_NAME = os.getenv("AI_MODEL", "gpt-4.1-mini")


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
        "online_model": "configured" if os.getenv("OPENAI_API_KEY") else "awaiting_configuration"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Online AI is not configured yet."
        )

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "Você é a AxisNode, uma assistente de IA útil, clara e competente."
            },
            {
                "role": "user",
                "content": message
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            result = await client.post(
                MODEL_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json=payload
            )

        if result.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="The AI provider returned an error."
            )

        data = result.json()
        response = data["choices"][0]["message"]["content"]

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the AI provider."
        )

    except (KeyError, IndexError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Invalid response from the AI provider."
        )

    with database() as db:
        db.execute(
            """
            INSERT INTO conversations
            (message, response, created_at)
            VALUES (?, ?, ?)
            """,
            (
                message,
                response,
                datetime.now(timezone.utc).isoformat()
            )
        )

    return ChatResponse(
        message=message,
        response=response,
        engine=MODEL_NAME,
        status="success"
    )


@app.get("/memory")
def get_memory():
    with database() as db:
        rows = db.execute("""
            SELECT id, message, response, created_at
            FROM conversations
            ORDER BY id DESC
            LIMIT 50
        """).fetchall()

    return {
        "conversations": [dict(row) for row in rows]
    }


@app.delete("/memory")
def clear_memory():
    with database() as db:
        db.execute("DELETE FROM conversations")

    return {"status": "memory_cleared"}
