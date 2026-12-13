from __future__ import annotations

import logging
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, List, Literal, Optional

from bson import ObjectId
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, FastAPI, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from starlette.middleware.cors import CORSMiddleware

from src.seed_data import (
    PLAYBOOK_PDF_NAME,
    PLAYBOOK_VIDEO_URL,
    SEEDED_PLAYS,
    VIDEO_START_SEC_BY_NAME,
)
from src.seed_questions import SEED_QUESTIONS
from src.seed_questions_extra import EXTRA_QUESTIONS
from src.auth import (
    create_local_token,
    get_current_principal,
    hash_password,
    require_role,
    verify_password,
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


@api_router.get("/health")
async def health():
    return {"status": "ok", "database": "connected"}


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
# Accounts and teams
# -----------------------------


class RegisterRequest(BaseModel):
    email: str
    password: str
    display_name: str
    role: str = "player"
    team_code: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class TeamCreateRequest(BaseModel):
    name: str
    code: str


class TeamMemberRequest(BaseModel):
    user_id: str
    role: str = "player"


def public_user(doc: dict) -> dict:
    return {
        "_id": oid_str(doc.get("_id")),
        "email": doc.get("email"),
        "display_name": doc.get("display_name"),
        "role": doc.get("role", "player"),
        "team_id": oid_str(doc.get("team_id")) if doc.get("team_id") else None,
    }


@api_router.post("/auth/register")
async def register(payload: RegisterRequest):
    if len(payload.password) < 8:
        raise HTTPException(status_code=400, detail="Le mot de passe doit contenir au moins 8 caracteres")
    if payload.role not in ("player", "coach", "admin"):
        raise HTTPException(status_code=400, detail="role invalide")

    email = payload.email.strip().lower()
    if await db.users.find_one({"email": email}):
        raise HTTPException(status_code=409, detail="Cet email est deja utilise")

    team_id = None
    team_role = payload.role
    if payload.team_code:
        team = await db.teams.find_one({"code": payload.team_code.strip().upper()})
        if not team:
            raise HTTPException(status_code=404, detail="Code equipe invalide")
        team_id = team["_id"]

    user_doc = {
        "email": email,
        "display_name": payload.display_name.strip(),
        "password_hash": hash_password(payload.password),
        "role": team_role,
        "team_id": team_id,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    token = create_local_token(
        str(result.inserted_id),
        role=team_role,
        team_id=str(team_id) if team_id else None,
    )
    return {"token": token, "user": public_user(user_doc)}


@api_router.post("/auth/login")
async def login(payload: LoginRequest):
    email = payload.email.strip().lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(payload.password, str(user.get("password_hash", ""))):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")

    token = create_local_token(
        oid_str(user["_id"]),
        role=user.get("role", "player"),
        team_id=oid_str(user.get("team_id")) if user.get("team_id") else None,
    )
    return {"token": token, "user": public_user(user)}


@api_router.get("/auth/me")
async def auth_me(principal: dict = Depends(get_current_principal)):
    if principal.get("auth_provider") == "firebase":
        uid = principal["sub"]
        user = await db.users.find_one({"firebase_uid": uid})
        if not user:
            user = {
                "_id": uid,
                "email": principal.get("email"),
                "display_name": principal.get("email", "").split("@")[0],
                "role": "player",
                "team_id": None,
            }
        return {"user": public_user(user)}

    user = await db.users.find_one({"_id": ObjectId(principal["sub"])})
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    return {"user": public_user(user)}


@api_router.post("/teams")
async def create_team(
    payload: TeamCreateRequest,
    principal: dict = Depends(get_current_principal),
):
    require_role(principal, {"coach", "admin"})
    code = payload.code.strip().upper()
    if await db.teams.find_one({"code": code}):
        raise HTTPException(status_code=409, detail="Ce code equipe existe deja")

    owner_id = None
    if principal.get("sub"):
        try:
            owner_id = ObjectId(principal["sub"])
        except Exception:
            owner_id = principal["sub"]

    result = await db.teams.insert_one(
        {
            "name": payload.name.strip(),
            "code": code,
            "owner_id": owner_id,
            "created_at": datetime.utcnow(),
        }
    )
    team_id = result.inserted_id
    if isinstance(owner_id, ObjectId):
        await db.users.update_one(
            {"_id": owner_id},
            {"$set": {"team_id": team_id, "role": "coach"}},
        )
    return {
        "team": {
            "_id": oid_str(team_id),
            "name": payload.name.strip(),
            "code": code,
        }
    }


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


# -----------------------------
# Quiz models (Phase B)
# -----------------------------


class QuestionPublic(BaseModel):
    id: str = Field(alias="_id")
    level: int
    type: str  # mcq | true_false
    play_id: Optional[str] = None
    play_name: str
    play_category: Optional[str] = None
    prompt: str
    choices: Optional[List[str]] = None
    explanation: Optional[str] = None


class QuizPublic(BaseModel):
    level: int
    questions: List[QuestionPublic]


class QuizGenerateResponse(BaseModel):
    quiz: QuizPublic
    cycle_restarted: bool = False


class QuizSessionGenerateRequest(BaseModel):
    level: Literal[1, 2, 3]
    limit: int = Field(default=10, ge=1, le=30)
    category: Optional[Literal["defense", "offense", "inbound"]] = None
    mode: Optional[Literal["theme", "mixed"]] = None
    seen: List[str] = Field(default_factory=list)


class AnswerIn(BaseModel):
    question_id: str
    value: Any


class QuizAttemptCreate(BaseModel):
    user_id: str
    level: int
    category: Optional[str] = None  # defense | offense | inbound (optionnel)
    question_ids: List[str]
    answers: List[AnswerIn]
    duration_sec: int


class Correction(BaseModel):
    question_id: str
    correct: bool
    correct_answer: Any
    prompt: str
    type: str
    choices: Optional[List[str]] = None
    explanation: Optional[str] = None
    play_name: Optional[str] = None


class QuizAttemptResult(BaseModel):
    score: int
    total: int
    duration_sec: int
    streak: int
    new_badges: List[str] = []
    corrections: List[Correction]


class QuizAttemptResponse(BaseModel):
    result: QuizAttemptResult


class RevealQuestionRequest(BaseModel):
    question_id: str


class RevealQuestionResponse(BaseModel):
    question_id: str
    correct_answer: Any
    explanation: Optional[str] = None
    type: str
    choices: Optional[List[str]] = None
    play_name: Optional[str] = None



# -----------------------------
# Learning Path models (Phase C)
# -----------------------------


class LearningStepLearn(BaseModel):
    type: str = "learn"
    title: str
    reason: str
    play_id: str


class LearningStepQuiz(BaseModel):
    type: str = "quiz"
    title: str
    reason: str
    level: int
    category: Optional[str] = None  # defense/offense/inbound
    mode: str = "mixed"  # mixed | theme


class LearningPathResponse(BaseModel):
    user_id: str
    current_level: int
    next_steps: List[dict]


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


class PlayCreateRequest(BaseModel):
    category: str
    name: str
    title: str
    objective: str
    key_rules: List[str] = []
    roles: List[str] = []
    keywords: List[str] = []
    source: Optional[dict] = None


class QuestionCreateRequest(BaseModel):
    level: int
    type: str
    play_id: str
    prompt: str
    answer: Any
    choices: Optional[List[str]] = None
    explanation: Optional[str] = None


@api_router.post("/plays")
async def create_play(
    payload: PlayCreateRequest,
    principal: dict = Depends(get_current_principal),
):
    require_role(principal, {"coach", "admin"})
    if payload.category not in ("defense", "offense", "inbound"):
        raise HTTPException(status_code=400, detail="categorie invalide")
    if await db.plays.find_one({"name": payload.name}):
        raise HTTPException(status_code=409, detail="Ce systeme existe deja")

    doc = payload.dict()
    doc["created_at"] = datetime.utcnow()
    doc["updated_at"] = datetime.utcnow()
    result = await db.plays.insert_one(doc)
    return {"play": clean_mongo({**doc, "_id": result.inserted_id})}


@api_router.put("/plays/{play_id}")
async def update_play(
    play_id: str,
    payload: PlayCreateRequest,
    principal: dict = Depends(get_current_principal),
):
    require_role(principal, {"coach", "admin"})
    try:
        oid = ObjectId(play_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail="play_id invalide") from e

    updates = payload.dict()
    updates["updated_at"] = datetime.utcnow()
    result = await db.plays.update_one({"_id": oid}, {"$set": updates})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Jeu introuvable")
    play = await db.plays.find_one({"_id": oid})
    return {"play": clean_mongo(play)}


@api_router.delete("/plays/{play_id}")
async def delete_play(
    play_id: str,
    principal: dict = Depends(get_current_principal),
):
    require_role(principal, {"coach", "admin"})
    try:
        oid = ObjectId(play_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail="play_id invalide") from e
    result = await db.plays.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Jeu introuvable")
    await db.questions.delete_many({"play_id": oid})
    return {"deleted": True}


@api_router.post("/questions")
async def create_question(
    payload: QuestionCreateRequest,
    principal: dict = Depends(get_current_principal),
):
    require_role(principal, {"coach", "admin"})
    if payload.level not in (1, 2, 3):
        raise HTTPException(status_code=400, detail="level doit etre 1, 2 ou 3")
    if payload.type not in ("mcq", "true_false"):
        raise HTTPException(status_code=400, detail="type invalide")
    try:
        play_oid = ObjectId(payload.play_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail="play_id invalide") from e

    play = await db.plays.find_one({"_id": play_oid})
    if not play:
        raise HTTPException(status_code=404, detail="Jeu introuvable")
    doc = payload.dict()
    doc["play_id"] = play_oid
    doc["play_name"] = play["name"]
    doc["play_category"] = play["category"]
    doc["created_at"] = datetime.utcnow()
    result = await db.questions.insert_one(doc)
    return {
        "question": {
            "_id": oid_str(result.inserted_id),
            "level": payload.level,
            "type": payload.type,
            "play_id": payload.play_id,
            "play_name": play["name"],
            "play_category": play["category"],
            "prompt": payload.prompt,
            "choices": payload.choices,
            "explanation": payload.explanation,
        }
    }

# -----------------------------
# Quiz endpoints (Phase B)
# -----------------------------


@api_router.post("/quizzes/generate", response_model=QuizGenerateResponse)
async def generate_session_quiz(payload: QuizSessionGenerateRequest):
    if payload.mode == "theme" and not payload.category:
        raise HTTPException(status_code=400, detail="mode=theme nécessite category")

    query: dict = {"level": payload.level}
    if payload.category:
        query["play_category"] = payload.category

    async def sample(match: dict) -> list[dict]:
        pipeline = [
            {"$match": match},
            {"$group": {"_id": "$prompt", "question": {"$first": "$$ROOT"}}},
            {"$replaceRoot": {"newRoot": "$question"}},
            {"$sample": {"size": payload.limit}},
            {"$project": {
                "_id": 1, "level": 1, "type": 1, "play_id": 1, "play_name": 1,
                "play_category": 1, "prompt": 1, "choices": 1, "explanation": 1,
            }},
        ]
        return await db.questions.aggregate(pipeline).to_list(length=payload.limit)

    unseen_query = dict(query)
    if payload.seen:
        unseen_query["prompt"] = {"$nin": payload.seen}
    docs = await sample(unseen_query)
    restarted = not docs and bool(payload.seen)
    if restarted:
        docs = await sample(query)
    if not docs:
        raise HTTPException(status_code=400, detail="Aucune question disponible pour ce quiz")

    for doc in docs:
        doc["_id"] = oid_str(doc.get("_id"))
        if isinstance(doc.get("play_id"), ObjectId):
            doc["play_id"] = oid_str(doc["play_id"])
    return {
        "quiz": {"level": payload.level, "questions": docs},
        "cycle_restarted": restarted,
    }


@api_router.get("/quizzes/generate", response_model=QuizGenerateResponse)
async def generate_quiz(
    level: int,
    limit: int = 10,
    category: Optional[str] = None,
    mode: Optional[str] = None,
):
    if level not in (1, 2, 3):
        raise HTTPException(status_code=400, detail="level doit être 1, 2 ou 3")
    if limit <= 0 or limit > 30:
        raise HTTPException(status_code=400, detail="limit invalide")

    query: dict = {"level": int(level)}
    if category:
        query["play_category"] = category

    # mode:
    # - None / "mixed": questions mélangées (comportement actuel)
    # - "theme": quiz 100% sur le thème (defense/offense/inbound) => nécessite category
    if mode == "theme" and not category:
        raise HTTPException(status_code=400, detail="mode=theme nécessite category")

    pipeline = [{"$match": query}, {"$sample": {"size": int(limit)}}]
    docs = await db.questions.aggregate(pipeline).to_list(length=limit)

    if len(docs) < limit:
        raise HTTPException(
            status_code=400,
            detail=f"Pas assez de questions pour level={level} (besoin {limit}, dispo {len(docs)})",
        )

    # Hide answers
    for d in docs:
        d["_id"] = oid_str(d.get("_id"))
        d.pop("answer", None)
        if isinstance(d.get("play_id"), ObjectId):
            d["play_id"] = oid_str(d.get("play_id"))

    return {"quiz": {"level": int(level), "questions": docs}}


@api_router.post("/questions/reveal", response_model=RevealQuestionResponse)
async def reveal_question(payload: RevealQuestionRequest):
    """Retourne la bonne réponse d’une question (pour correction question par question)."""
    try:
        oid = ObjectId(payload.question_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail="question_id invalide") from e

    q = await db.questions.find_one({"_id": oid})
    if not q:
        raise HTTPException(status_code=404, detail="Question introuvable")

    return {
        "question_id": oid_str(q.get("_id")),
        "correct_answer": q.get("answer"),
        "explanation": q.get("explanation"),
        "type": q.get("type"),
        "choices": q.get("choices"),
        "play_name": q.get("play_name"),
    }



@api_router.post("/quiz-attempts", response_model=QuizAttemptResponse)
async def submit_quiz_attempt(payload: QuizAttemptCreate):
    if payload.level not in (1, 2, 3):
        raise HTTPException(status_code=400, detail="level doit être 1, 2 ou 3")
    if payload.duration_sec < 0:
        raise HTTPException(status_code=400, detail="duration_sec invalide")
    if len(payload.question_ids) == 0:
        raise HTTPException(status_code=400, detail="question_ids vide")

    # Map answers by question_id
    answers_by_id: dict[str, Any] = {a.question_id: a.value for a in payload.answers}

    # Fetch questions
    oids: list[ObjectId] = []
    for qid in payload.question_ids:
        try:
            oids.append(ObjectId(qid))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"question_id invalide: {qid}") from e

    questions = await db.questions.find({"_id": {"$in": oids}}).to_list(length=len(oids))
    if len(questions) != len(oids):
        raise HTTPException(status_code=400, detail="Certaines questions sont introuvables")

    score = 0
    corrections: list[dict] = []

    for q in questions:
        qid_str = oid_str(q.get("_id"))
        q_type = q.get("type")
        correct_answer = q.get("answer")
        user_value = answers_by_id.get(qid_str)

        # Normalize MCQ answer to upper-case letter
        if q_type == "mcq" and isinstance(user_value, str):
            user_value = user_value.strip().upper()

        is_correct = user_value == correct_answer
        if is_correct:
            score += 1

        corrections.append(
            {
                "question_id": qid_str,
                "correct": bool(is_correct),
                "correct_answer": correct_answer,
                "prompt": q.get("prompt"),
                "type": q_type,
                "choices": q.get("choices"),
                "explanation": q.get("explanation"),
                "play_name": q.get("play_name"),
            }
        )

    total = len(questions)

    # Define "pass" = >= 70%
    pass_threshold = int((total * 0.7) + 0.9999)
    passed = score >= pass_threshold

    # Streak: consecutive passed quizzes (projection)
    last = (
        await db.quiz_attempts.find(
            {"user_id": payload.user_id},
            {"streak_after": 1, "created_at": 1},
        )
        .sort("created_at", -1)
        .limit(1)
        .to_list(1)
    )
    prev_streak = int(last[0].get("streak_after", 0)) if last else 0
    streak_after = (prev_streak + 1) if passed else 0

    # Badges (Phase D+):
    # - 3 badges sur le nombre TOTAL de quiz réussis
    # - 1 badge par thème quand tu réussis 2 quiz "Boss" (niveau 3) sur ce thème
    #   (thème = Attaque/Défense/Remises)
    new_badges: list[str] = []
    progress = await db.user_progress.find_one({"user_id": payload.user_id})
    existing_badges = set((progress or {}).get("badges", []))

    passed_total = int((progress or {}).get("passed_quiz_total", 0))
    boss_passed_by_category = dict((progress or {}).get("boss_passed_by_category", {}))

    def award(badge: str):
        if badge not in existing_badges:
            new_badges.append(badge)
            existing_badges.add(badge)

    # Update totals
    if passed:
        passed_total += 1

    # Theme detection for this attempt
    categories_in_quiz = {q.get("play_category") for q in questions if q.get("play_category")}
    inferred_category = list(categories_in_quiz)[0] if len(categories_in_quiz) == 1 else None
    attempt_category = payload.category or inferred_category

    if passed and payload.level == 3 and attempt_category in ("defense", "offense", "inbound"):
        boss_passed_by_category[attempt_category] = int(boss_passed_by_category.get(attempt_category, 0)) + 1

    # Total-success badges (3 paliers)
    if passed_total >= 3:
        award("Victoires x3")
    if passed_total >= 10:
        award("Victoires x10")
    if passed_total >= 20:
        award("Victoires x20")

    # Theme badges (2 boss quiz réussis sur le thème)
    if int(boss_passed_by_category.get("defense", 0)) >= 2:
        award("Boss Défense")
    if int(boss_passed_by_category.get("offense", 0)) >= 2:
        award("Boss Attaque")
    if int(boss_passed_by_category.get("inbound", 0)) >= 2:
        award("Boss Remises")

    attempt_doc = {
        "user_id": payload.user_id,
        "level": int(payload.level),
        "category": attempt_category,
        "created_at": datetime.utcnow(),
        "question_ids": payload.question_ids,
        "answers": [a.dict() for a in payload.answers],
        "score": int(score),
        "duration_sec": int(payload.duration_sec),
        "streak_after": int(streak_after),
    }
    await db.quiz_attempts.insert_one(attempt_doc)

    # Upsert progress
    best_streak = max(int((progress or {}).get("best_streak", 0)), streak_after)
    await db.user_progress.update_one(
        {"user_id": payload.user_id},
        {
            "$set": {
                "user_id": payload.user_id,
                "current_streak": streak_after,
                "best_streak": best_streak,
                "badges": list(existing_badges),
                "passed_quiz_total": int(passed_total),
                "boss_passed_by_category": boss_passed_by_category,
                "updated_at": datetime.utcnow(),
            }
        },
        upsert=True,
    )

    return {
        "result": {
            "score": score,
            "total": total,
            "duration_sec": payload.duration_sec,
            "streak": streak_after,
            "new_badges": new_badges,
            "corrections": corrections,
        }
    }


@api_router.get("/learning-path", response_model=LearningPathResponse)
async def learning_path(user_id: str):
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id manquant")

    # Fetch last attempts (projection: only what we use)
    attempts = (
        await db.quiz_attempts.find(
            {"user_id": user_id},
            {"level": 1, "score": 1, "category": 1, "created_at": 1},
        )
        .sort("created_at", -1)
        .limit(50)
        .to_list(50)
    )

    # If user is new: start with a simple flow
    if not attempts:
        # default: start on defense basics
        play = await db.plays.find_one({"name": "Repli défensif"})
        if not play:
            play = await db.plays.find_one({})
        play_id = oid_str(play.get("_id")) if play else ""
        return {
            "user_id": user_id,
            "current_level": 1,
            "next_steps": [
                {
                    "type": "learn",
                    "title": "Mission 1: apprends le repli défensif",
                    "reason": "Tu démarres: on commence par un essentiel.",
                    "play_id": play_id,
                },
                {
                    "type": "quiz",
                    "title": "Mission 2: quiz Rookie (mix)",
                    "reason": "10 questions pour te mettre dans le rythme.",
                    "level": 1,
                    "mode": "mixed",
                },
            ],
        }

    # Compute accuracy by level
    level_stats = {1: {"s": 0, "n": 0}, 2: {"s": 0, "n": 0}, 3: {"s": 0, "n": 0}}
    for a in attempts:
        lvl = int(a.get("level", 0))
        if lvl not in (1, 2, 3):
            continue
        score = int(a.get("score", 0))
        level_stats[lvl]["s"] += score
        level_stats[lvl]["n"] += 1

    def level_accuracy(lvl: int) -> float:
        n = level_stats[lvl]["n"]
        return (level_stats[lvl]["s"] / float(n * 10)) if n else 0.0

    current_level = 1
    if level_stats[1]["n"] >= 2 and level_accuracy(1) >= 0.8:
        current_level = 2
    if level_stats[2]["n"] >= 2 and level_accuracy(2) >= 0.8:
        current_level = 3

    # Compute stats by category (use stored attempt category; ignore mixed attempts without category)
    cats = ["defense", "offense", "inbound"]
    cat_scores: dict[str, list[int]] = {c: [] for c in cats}
    for a in attempts:
        c = a.get("category")
        if c in cat_scores:
            cat_scores[c].append(int(a.get("score", 0)))

    def cat_avg(cat: str) -> float:
        scores = cat_scores.get(cat) or []
        scores = scores[:5]  # last 5
        return (sum(scores) / float(len(scores))) if scores else -1.0

    # Pick focus category: lowest average among categories attempted, else defense
    attempted = [c for c in cats if cat_avg(c) >= 0]
    if attempted:
        focus_category = sorted(attempted, key=lambda c: cat_avg(c))[0]
        focus_reason = f"Ton score est le plus bas en {focus_category}."
    else:
        focus_category = "defense"
        focus_reason = "On part sur la défense pour construire une base solide."

    # Choose level for the mission
    focus_level = current_level
    if current_level == 3 and cat_avg(focus_category) >= 0 and cat_avg(focus_category) < 6.0:
        # If you're struggling in Boss on that theme, step down once
        focus_level = 2

    # Pick a play from that category (random)
    play_pick = (
        await db.plays.aggregate(
            [{"$match": {"category": focus_category}}, {"$sample": {"size": 1}}]
        ).to_list(1)
    )
    play = play_pick[0] if play_pick else None
    play_id = oid_str(play.get("_id")) if play else ""
    play_name = play.get("name") if play else "un système"

    cat_label = {
        "defense": "Défense",
        "offense": "Attaque",
        "inbound": "Remises",
    }.get(focus_category, focus_category)

    next_steps = [
        {
            "type": "learn",
            "title": f"Mission: revois {play_name}",
            "reason": focus_reason,
            "play_id": play_id,
        },
        {
            "type": "quiz",
            "title": f"Mission: quiz {cat_label} (niveau {focus_level})",
            "reason": "Tu réponds, tu regardes la correction, tu progresses.",
            "level": int(focus_level),
            "category": focus_category,
            "mode": "theme",
        },
    ]

    # Bonus: if you are doing well, propose a Boss challenge
    if current_level < 3 and level_accuracy(current_level) >= 0.85:
        next_steps.append(
            {
                "type": "quiz",
                "title": "Bonus: défi Boss (mix)",
                "reason": "Si tu le réussis, tu passes un cap.",
                "level": 3,
                "mode": "mixed",
            }
        )

    return {"user_id": user_id, "current_level": current_level, "next_steps": next_steps}


@api_router.get("/quiz-attempts")
async def list_quiz_attempts(user_id: str, limit: int = 50):
    if limit <= 0 or limit > 200:
        raise HTTPException(status_code=400, detail="limit invalide")

    attempts = (
        await db.quiz_attempts.find(
            {"user_id": user_id},
            {
                "level": 1,
                "score": 1,
                "duration_sec": 1,
                "created_at": 1,
                "streak_after": 1,
                "category": 1,
                "question_ids": 1,
            },
        )
        .sort("created_at", -1)
        .limit(int(limit))
        .to_list(int(limit))
    )

    # Clean ids
    for a in attempts:
        a["_id"] = oid_str(a.get("_id"))

    return {"attempts": attempts}



@api_router.get("/progress/overview")
async def progress_overview(user_id: str):
    """Stats + badges + séries pour l’écran Progression (Phase D)."""
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id manquant")

    progress = await db.user_progress.find_one({"user_id": user_id})
    badges = (progress or {}).get("badges", [])
    current_streak = int((progress or {}).get("current_streak", 0))
    best_streak = int((progress or {}).get("best_streak", 0))

    attempts = (
        await db.quiz_attempts.find(
            {"user_id": user_id},
            {"score": 1, "question_ids": 1, "duration_sec": 1, "level": 1, "created_at": 1},
        )
        .sort("created_at", -1)
        .limit(1000)
        .to_list(length=1000)
    )
    attempts_count = len(attempts)

    # Basic aggregates
    total_score = 0
    total_time = 0
    best_score = 0
    total_questions = 0

    by_level: dict[int, dict] = {
        1: {"attempts": 0, "total_score": 0, "total_questions": 0},
        2: {"attempts": 0, "total_score": 0, "total_questions": 0},
        3: {"attempts": 0, "total_score": 0, "total_questions": 0},
    }

    for a in attempts:
        score = int(a.get("score", 0))
        qids = a.get("question_ids", []) or []
        qcount = len(qids)
        duration = int(a.get("duration_sec", 0))
        lvl = int(a.get("level", 0))

        total_score += score
        total_time += duration
        total_questions += qcount
        best_score = max(best_score, score)

        if lvl in by_level:
            by_level[lvl]["attempts"] += 1
            by_level[lvl]["total_score"] += score
            by_level[lvl]["total_questions"] += qcount

    avg_score = (total_score / attempts_count) if attempts_count else 0.0
    avg_time = (total_time / attempts_count) if attempts_count else 0.0

    by_level_out: dict[str, dict] = {}
    for lvl, data in by_level.items():
        a_ct = int(data["attempts"])
        if a_ct == 0:
            by_level_out[str(lvl)] = {"attempts": 0, "avg_score": 0.0, "accuracy": 0.0}
            continue
        lvl_avg = float(data["total_score"]) / a_ct
        denom = int(data["total_questions"]) or (a_ct * 10)
        accuracy = float(data["total_score"]) / float(denom) if denom else 0.0
        by_level_out[str(lvl)] = {"attempts": a_ct, "avg_score": lvl_avg, "accuracy": accuracy}

    # Current streak best-effort: last attempt streak_after
    last = (
        await db.quiz_attempts.find(
            {"user_id": user_id},
            {"streak_after": 1, "created_at": 1},
        )
        .sort("created_at", -1)
        .limit(1)
        .to_list(1)
    )
    current_streak_from_attempt = int(last[0].get("streak_after", 0)) if last else 0

    return {
        "user_id": user_id,
        "badges": badges,
        "streak": {
            "current": max(current_streak, current_streak_from_attempt),
            "best": best_streak,
        },
        "stats": {
            "attempts": attempts_count,
            "avg_score": avg_score,
            "best_score": best_score,
            "avg_time_sec": avg_time,
            "total_questions": total_questions,
            "by_level": by_level_out,
        },
    }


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

    # Seed questions
    # 1) first seed if empty
    q_count = await db.questions.count_documents({})
    if q_count == 0:
        logger.info("Seeding questions collection...")
        plays = await db.plays.find({}).to_list(500)
        plays_by_name = {p.get("name"): p for p in plays}

        docs = []
        for q in SEED_QUESTIONS + EXTRA_QUESTIONS:
            play = plays_by_name.get(q.get("play_name"))
            if not play:
                continue
            doc = {**q}
            doc["play_id"] = play.get("_id")
            doc["play_category"] = play.get("category")
            docs.append(doc)

        if docs:
            await db.questions.insert_many(docs)
        logger.info("Seed questions done (%s).", len(docs))

    # 2) then top-up per (level, category) so that theme quizzes always have 10 questions
    #    We insert only the missing amount.
    plays = await db.plays.find({}).to_list(500)
    plays_by_name = {p.get("name"): p for p in plays}

    async def count_q(level: int, cat: str) -> int:
        return await db.questions.count_documents({"level": int(level), "play_category": cat})

    targets = [
        (1, "defense"), (1, "offense"), (1, "inbound"),
        (2, "defense"), (2, "offense"), (2, "inbound"),
        (3, "defense"), (3, "offense"), (3, "inbound"),
    ]

    for lvl, cat in targets:
        current = await count_q(lvl, cat)
        missing = max(0, 10 - int(current))
        if missing == 0:
            continue

        pool = [q for q in (SEED_QUESTIONS + EXTRA_QUESTIONS) if q.get("level") == lvl]
        # Keep only questions that belong to this category (via play_name lookup)
        docs_to_add = []
        for q in pool:
            play = plays_by_name.get(q.get("play_name"))
            if not play:
                continue
            if play.get("category") != cat:
                continue
            # Avoid duplicates by prompt
            exists = await db.questions.count_documents({"level": lvl, "play_category": cat, "prompt": q.get("prompt")})
            if exists:
                continue
            doc = {**q}
            doc["play_id"] = play.get("_id")
            doc["play_category"] = play.get("category")
            docs_to_add.append(doc)
            if len(docs_to_add) >= missing:
                break

        if docs_to_add:
            await db.questions.insert_many(docs_to_add)
            logger.info("Topped up questions for level=%s category=%s (+%s)", lvl, cat, len(docs_to_add))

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

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
