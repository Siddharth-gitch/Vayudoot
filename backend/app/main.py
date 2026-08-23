from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.config import get_settings
from app.database import init_db

settings = get_settings()
STATIC = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Vayudoot",
    description="Conversational weather intelligence for India — MoES / IMD SIH 2026",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/api")
async def root():
    return {
        "name": "Vayudoot",
        "tagline": "The Wind's Messenger",
        "org": "Built for Ministry of Earth Sciences / India Meteorological Department",
        "problem": "SIH 2026 PS 26068 — WeatherGPT",
    }


if STATIC.exists():
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def spa(full_path: str):
        file = STATIC / full_path
        if full_path and file.exists() and file.is_file():
            return FileResponse(file)
        return FileResponse(STATIC / "index.html")
