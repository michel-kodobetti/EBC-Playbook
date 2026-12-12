from __future__ import annotations

import os
import uuid
from datetime import datetime, timedelta
from typing import Any

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request


JWT_SECRET = os.getenv("JWT_SECRET", "change-me-for-production")
JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_local_token(user_id: str, role: str = "player", team_id: str | None = None) -> str:
    payload = {
        "sub": user_id,
        "role": role,
        "team_id": team_id,
        "type": "local",
        "exp": datetime.utcnow() + timedelta(days=30),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_local_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="Session invalide ou expiree") from exc


def bearer_token(request: Request) -> str | None:
    authorization = request.headers.get("Authorization")
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Authorization Bearer requise")
    return token


async def get_current_principal(request: Request) -> dict[str, Any]:
    token = bearer_token(request)
    if not token:
        raise HTTPException(status_code=401, detail="Authentification requise")

    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    project_id = os.getenv("FIREBASE_PROJECT_ID")
    if credentials_path or project_id:
        try:
            import firebase_admin
            from firebase_admin import auth as firebase_auth
            from firebase_admin import credentials

            if not firebase_admin._apps:
                if credentials_path:
                    firebase_admin.initialize_app(credentials.Certificate(credentials_path))
                elif project_id:
                    firebase_admin.initialize_app(options={"projectId": project_id})
            verified = firebase_auth.verify_id_token(token)
            return {
                "sub": verified["uid"],
                "firebase_uid": verified["uid"],
                "email": verified.get("email"),
                "auth_provider": "firebase",
            }
        except Exception as exc:
            raise HTTPException(status_code=401, detail="Jeton Firebase invalide") from exc

    payload = decode_local_token(token)
    return {
        "sub": payload["sub"],
        "role": payload.get("role", "player"),
        "team_id": payload.get("team_id"),
        "auth_provider": "local",
    }


def require_role(principal: dict[str, Any], allowed: set[str]) -> None:
    role = principal.get("role")
    if role not in allowed:
        raise HTTPException(status_code=403, detail="Droits insuffisants")
