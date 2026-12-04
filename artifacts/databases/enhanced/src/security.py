"""
Authentication, password hashing (bcrypt), JWT token lifecycle, and RBAC dependencies.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ASCENDING
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from src.config import Settings, get_settings


class Role(str, Enum):
    """Role-based access control levels for Grazioso Salvare API."""

    ADMIN = "admin"
    TRAINER = "trainer"
    VIEWER = "viewer"


class UserCreate(BaseModel):
    """Registration payload for creating a new authenticated API user."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(..., min_length=8, max_length=128)
    role: Role = Field(default=Role.VIEWER)


class LoginRequest(BaseModel):
    """Login credentials payload."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """OAuth2-style bearer token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    role: Role


class AuthenticatedUser(BaseModel):
    """Decoded JWT identity injected into protected FastAPI routes."""

    username: str
    role: Role


bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt with a fresh per-user salt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Constant-time verification of a plaintext password against a bcrypt digest."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def create_access_token(
    username: str,
    role: Role,
    settings: Settings | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """Mint a signed HMAC-SHA256 JWT containing subject, role, and expiration claims."""
    cfg = settings or get_settings()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=cfg.JWT_EXPIRE_MINUTES))
    payload: dict[str, Any] = {
        "sub": username,
        "role": role.value,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, cfg.JWT_SECRET_KEY, algorithm=cfg.JWT_ALGORITHM)


def decode_access_token(token: str, settings: Settings | None = None) -> AuthenticatedUser:
    """Verify JWT signature and expiration and return the authenticated user identity."""
    cfg = settings or get_settings()
    try:
        payload = jwt.decode(
            token,
            cfg.JWT_SECRET_KEY,
            algorithms=[cfg.JWT_ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )
        return AuthenticatedUser(username=payload["sub"], role=Role(payload["role"]))
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except (jwt.InvalidTokenError, ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


class UserRepository:
    """MongoDB-backed user credential store storing bcrypt password hashes."""

    def __init__(self, database: Database):
        self.collection = database["users"]
        self.collection.create_index([("username", ASCENDING)], unique=True, name="ux_username")

    def create_user(self, payload: UserCreate) -> dict[str, Any]:
        """Persist a new user with a bcrypt-hashed password."""
        doc = {
            "username": payload.username,
            "password_hash": hash_password(payload.password),
            "role": payload.role.value,
            "created_at": datetime.now(timezone.utc),
        }
        try:
            self.collection.insert_one(doc)
        except DuplicateKeyError as exc:
            raise ValueError(f"Username '{payload.username}' already exists.") from exc
        return {"username": payload.username, "role": payload.role.value}

    def authenticate(self, username: str, password: str) -> AuthenticatedUser | None:
        """Verify username and password, returning AuthenticatedUser on match."""
        record = self.collection.find_one({"username": username})
        if not record:
            return None
        if not verify_password(password, record.get("password_hash", "")):
            return None
        return AuthenticatedUser(username=record["username"], role=Role(record["role"]))


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
) -> AuthenticatedUser:
    """FastAPI dependency enforcing a valid Bearer JWT on protected endpoints."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return decode_access_token(credentials.credentials, settings=settings)


def require_roles(*allowed_roles: Role):
    """FastAPI dependency factory restricting route access to specified RBAC roles."""

    def _role_guard(
        current_user: AuthenticatedUser = Depends(get_current_user),
    ) -> AuthenticatedUser:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_user.role.value}' is not authorized for this operation.",
            )
        return current_user

    return _role_guard
