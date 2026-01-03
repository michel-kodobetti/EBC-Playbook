from __future__ import annotations

import logging
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from bson import ObjectId
from dotenv import load_dotenv
from fastapi import APIRouter, FastAPI, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from starlette.middleware.cors import CORSMiddleware

from src.seed_data import (
    PLAYBOOK_PDF_NAME,
    PLAYBOOK_VIDEO_URL,
    SEEDED_PLAYS,
    VIDEO_START_SEC_BY_NAME,
)


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

# MongoDB connection
mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

app = FastAPI()
api_router = APIRouter(prefix="/api")

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# -----------------------------
# Helpers
# -----------------------------

def oid_str(oid: Any) -> str:
    return str(oid) if oid is not None else ""


def clean_mongo(doc: dict) -> dict:
    if not doc:
        return doc
    doc["_id"] = oid_str(doc.get("_id"))
    return doc


# -----------------------------
# Legacy sample endpoints (keep)
# -----------------------------


class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class StatusCheckCreate(BaseModel):
    client_name: str


@api_router.get("/")
async def root():
    return {"message": "Playbook API OK"}


@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_obj = StatusCheck(**input.dict())
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj


@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]


# -----------------------------
# Playbook endpoints (Phase A)
# -----------------------------


class PlaySourcePDF(BaseModel):
    name: str


class PlaySource(BaseModel):
    pdf: Optional[PlaySourcePDF] = None
    videoUrl: Optional[str] = None


class PlayPublic(BaseModel):
    id: str = Field(alias="_id")
    category: str
    name: str
    title: str
    objective: str
    key_rules: List[str] = []
    roles: List[str] = []
    keywords: List[str] = []
    source: Optional[PlaySource] = None


@api_router.get("/plays")
async def list_plays(category: Optional[str] = None):
    query: dict = {}
    if category:
        query["category"] = category
    plays = await db.plays.find(query).sort("category", 1).to_list(200)
    return {"plays": [clean_mongo(p) for p in plays]}


@api_router.get("/plays/{play_id}")
async def get_play(play_id: str):
    try:
        oid = ObjectId(play_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail="play_id invalide") from e

    play = await db.plays.find_one({"_id": oid})
    if not play:
        raise HTTPException(status_code=404, detail="Jeu introuvable")
    return {"play": clean_mongo(play)}


@app.on_event("startup")
async def seed_if_needed():
    # Seed plays only if DB is empty
    count = await db.plays.count_documents({})
    if count == 0:
        logger.info("Seeding plays collection with initial playbook data...")
        await db.plays.insert_many(SEEDED_PLAYS)
        logger.info("Seed done.")

    # --- Data sync / migrations (safe, id-based navigation in app) ---
    # Rename older naming to match what you use in video/coach talk
    await db.plays.update_many(
        {"name": "Côté 1"},
        {
            "$set": {
                "name": "Remise côté",
                "title": "Remise côté",
            }
        },
    )

    # Insert any missing plays from seed data (when we add new chapters later)
    for play in SEEDED_PLAYS:
        name = play.get("name")
        if not name:
            continue
        existing = await db.plays.count_documents({"name": name})
        if existing == 0:
            await db.plays.insert_one(play)

    # Ensure video timestamps exist for known plays (so the video opens at the right moment)
    # We update even if videoStartSec already exists, because timings may evolve.
    for play_name, start_sec in VIDEO_START_SEC_BY_NAME.items():
        await db.plays.update_many(
            {"name": play_name},
            {
                "$set": {
                    "source.videoStartSec": int(start_sec),
                    "source.videoUrl": PLAYBOOK_VIDEO_URL,
                    "source.pdf.name": PLAYBOOK_PDF_NAME,
                }
            },
        )


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
