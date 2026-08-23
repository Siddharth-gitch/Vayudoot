from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

import aiosqlite

DB_PATH = Path(__file__).resolve().parent.parent / "vayudoot.db"


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                title TEXT,
                lang TEXT DEFAULT 'en',
                place TEXT,
                lat REAL,
                lon REAL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                payload TEXT,
                created_at REAL NOT NULL,
                FOREIGN KEY(conversation_id) REFERENCES conversations(id)
            );
            CREATE TABLE IF NOT EXISTS watches (
                id TEXT PRIMARY KEY,
                place TEXT NOT NULL,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                kinds TEXT NOT NULL,
                lang TEXT DEFAULT 'en',
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS query_log (
                id TEXT PRIMARY KEY,
                q TEXT,
                intent TEXT,
                place TEXT,
                latency_ms INTEGER,
                created_at REAL NOT NULL
            );
            """
        )
        await db.commit()


async def new_conversation(lang: str = "en", place: str | None = None, lat=None, lon=None) -> dict:
    cid = uuid.uuid4().hex
    now = time.time()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO conversations(id, created_at, updated_at, title, lang, place, lat, lon) VALUES (?,?,?,?,?,?,?,?)",
            (cid, now, now, "New briefing", lang, place, lat, lon),
        )
        await db.commit()
    return {"id": cid, "lang": lang, "place": place, "lat": lat, "lon": lon}


async def add_message(conversation_id: str, role: str, content: str, payload: dict | None = None) -> None:
    now = time.time()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO messages(id, conversation_id, role, content, payload, created_at) VALUES (?,?,?,?,?,?)",
            (uuid.uuid4().hex, conversation_id, role, content, json.dumps(payload or {}), now),
        )
        await db.execute(
            "UPDATE conversations SET updated_at=?, title=CASE WHEN title='New briefing' THEN ? ELSE title END WHERE id=?",
            (now, (content or "")[:72], conversation_id),
        )
        await db.commit()


async def get_history(conversation_id: str, limit: int = 16) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT role, content, payload, created_at FROM messages WHERE conversation_id=? ORDER BY created_at DESC LIMIT ?",
            (conversation_id, limit),
        )
        rows = await cur.fetchall()
    out = []
    for r in reversed(rows):
        out.append(
            {
                "role": r["role"],
                "content": r["content"],
                "payload": json.loads(r["payload"] or "{}"),
                "created_at": r["created_at"],
            }
        )
    return out


async def list_conversations(limit: int = 30) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT id, title, lang, place, updated_at FROM conversations ORDER BY updated_at DESC LIMIT ?",
            (limit,),
        )
        rows = await cur.fetchall()
    return [dict(r) for r in rows]


async def log_query(q: str, intent: str, place: str | None, latency_ms: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO query_log(id, q, intent, place, latency_ms, created_at) VALUES (?,?,?,?,?,?)",
            (uuid.uuid4().hex, q, intent, place, latency_ms, time.time()),
        )
        await db.commit()


async def add_watch(place: str, lat: float, lon: float, kinds: list[str], lang: str = "en") -> dict:
    wid = uuid.uuid4().hex
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO watches(id, place, lat, lon, kinds, lang, created_at) VALUES (?,?,?,?,?,?,?)",
            (wid, place, lat, lon, json.dumps(kinds), lang, time.time()),
        )
        await db.commit()
    return {"id": wid, "place": place, "lat": lat, "lon": lon, "kinds": kinds}


async def list_watches() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM watches ORDER BY created_at DESC")
        rows = await cur.fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["kinds"] = json.loads(d["kinds"])
        out.append(d)
    return out
