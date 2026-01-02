from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class PlaySourcePDF(BaseModel):
    name: str


class PlaySource(BaseModel):
    pdf: Optional[PlaySourcePDF] = None
    videoUrl: Optional[str] = None


class Play(BaseModel):
    id: str = Field(alias="_id")
    category: Literal["defense", "offense", "inbound"]
    name: str
    title: str
    objective: str
    key_rules: list[str] = []
    roles: list[str] = []
    keywords: list[str] = []
    source: Optional[PlaySource] = None


class PlayCreate(BaseModel):
    category: Literal["defense", "offense", "inbound"]
    name: str
    title: str
    objective: str
    key_rules: list[str] = []
    roles: list[str] = []
    keywords: list[str] = []
    source: Optional[PlaySource] = None


class QuizAttempt(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    level: int
    created_at: datetime = Field(default_factory=datetime.utcnow)
    question_ids: list[str]
    answers: list[dict]
    score: int
    duration_sec: int
    streak_after: int
