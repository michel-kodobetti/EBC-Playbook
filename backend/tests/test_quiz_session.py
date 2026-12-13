import asyncio
import os
from types import SimpleNamespace

import pytest
from bson import ObjectId
from fastapi import HTTPException
from pydantic import ValidationError

os.environ.setdefault("MONGO_URL", "mongodb://127.0.0.1:27017")
os.environ.setdefault("DB_NAME", "quiz_tests")

import server


class FakeQuestions:
    def __init__(self, documents):
        self.documents = documents

    def aggregate(self, pipeline):
        match = pipeline[0]["$match"]
        assert pipeline[1] == {"$group": {"_id": "$prompt", "question": {"$first": "$$ROOT"}}}
        assert pipeline[2] == {"$replaceRoot": {"newRoot": "$question"}}
        projection = pipeline[4]["$project"]
        assert "answer" not in projection
        matching = [
            doc for doc in self.documents
            if doc["level"] == match["level"]
            and ("play_category" not in match or doc["play_category"] == match["play_category"])
            and doc["prompt"] not in match.get("prompt", {}).get("$nin", [])
        ]
        unique = {}
        for doc in matching:
            unique.setdefault(doc["prompt"], doc)
        limit = pipeline[3]["$sample"]["size"]
        results = [
            {key: value for key, value in doc.items() if key in projection}
            for doc in list(unique.values())[:limit]
        ]

        class Cursor:
            async def to_list(self, length):
                return results[:length]

        return Cursor()


def question(prompt, category="offense"):
    return {
        "_id": ObjectId(), "level": 1, "type": "true_false", "play_name": "Test",
        "play_category": category, "prompt": prompt, "answer": True,
    }


def generate(**kwargs):
    return asyncio.run(server.generate_session_quiz(server.QuizSessionGenerateRequest(**kwargs)))


def test_unseen_questions_are_unique_and_exclude_answers(monkeypatch):
    docs = [question("A"), question("A"), question("B"), question("C", "defense")]
    monkeypatch.setattr(server, "db", SimpleNamespace(questions=FakeQuestions(docs)))

    response = generate(level=1, category="offense", seen=["A"])
    assert [q["prompt"] for q in response["quiz"]["questions"]] == ["B"]
    assert response["cycle_restarted"] is False
    assert "answer" not in response["quiz"]["questions"][0]
    serialized = server.QuizGenerateResponse(**response).model_dump(by_alias=True)
    assert serialized["quiz"]["questions"][0]["_id"]

    first = generate(level=1)
    assert [q["prompt"] for q in first["quiz"]["questions"]] == ["A", "B", "C"]


def test_exhausted_theme_restarts_only_that_theme(monkeypatch):
    docs = [question("A"), question("B"), question("C", "defense")]
    monkeypatch.setattr(server, "db", SimpleNamespace(questions=FakeQuestions(docs)))
    response = generate(level=1, category="offense", seen=["A", "B"])
    assert response["cycle_restarted"] is True
    assert [q["prompt"] for q in response["quiz"]["questions"]] == ["A", "B"]
    with pytest.raises(HTTPException, match="Aucune question"):
        generate(level=1, category="inbound", seen=["A"])


def test_invalid_session_quiz_parameters_are_rejected():
    with pytest.raises(ValidationError):
        server.QuizSessionGenerateRequest(level=4)
    with pytest.raises(ValidationError):
        server.QuizSessionGenerateRequest(level=1, category="inconnu")
    with pytest.raises(HTTPException, match="nécessite category"):
        generate(level=1, mode="theme")
