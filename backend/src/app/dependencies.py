"""
Dependencies.
"""

from typing import Annotated, TypeAlias

import jwt
from fastapi import (
    Cookie,
    Depends,
    HTTPException,
    WebSocket,
    WebSocketException,
    status,
)
from jwt.exceptions import PyJWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db, session_local
from app.models import StudentProfile, User
from app.settings import settings


def decode_access_token(token: str | None) -> int | None:

    if not token:
        return None

    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str | None = payload.get("sub")
        scope: str | None = payload.get("scope")

        if user_id is None or scope == "2fa_pending":
            return None
    except (PyJWTError, ValueError):
        return None

    return int(user_id)


def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    access_token: Annotated[str | None, Cookie()] = None,
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user_id = decode_access_token(access_token)
    if user_id is None:
        raise credentials_exception

    user = db.get(User, user_id)
    if user is None:
        raise credentials_exception

    return user


def get_current_student_profile(
    current_user: Annotated[User, Depends(get_current_user)],
) -> StudentProfile:
    """
    Returns the profile of the logged student.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden to non student users",
        )
    return current_user.student_profile


CurrentUserDep: TypeAlias = Annotated[User, Depends(get_current_user)]

StudentDep: TypeAlias = Annotated[StudentProfile, Depends(get_current_student_profile)]

DbDep: TypeAlias = Annotated[Session, Depends(get_db)]


def get_current_student_id_ws(
    websocket: WebSocket
) -> int:
    """
    Returns the id of the logged student.

    Checks origin, token and student profile.
    """

    # Check the origin
    origin = websocket.headers.get("origin")
    if origin not in settings.allowed_origins:
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Origin not allowed"
        )

    token = websocket.cookies.get("access_token")
    user_id = decode_access_token(token)

    if user_id is None:
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Unauthorized"
        )
  
    with session_local() as db:
        stmt = select(StudentProfile.id).where(StudentProfile.user_id == user_id)
        student_id = db.scalar(stmt)


    if student_id is None:
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION,
            reason="Forbidden to non student users",
        )

    return student_id


StudentIdWsDep: TypeAlias = Annotated[int, Depends(get_current_student_id_ws)]
