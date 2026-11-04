"""
Dependencies.
"""

from typing import Annotated, TypeAlias

import jwt
from fastapi import Cookie, Depends, HTTPException, status
from jwt.exceptions import PyJWTError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import StudentProfile, User
from app.settings import settings


def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    access_token: Annotated[str | None, Cookie()] = None,
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not access_token:
        raise credentials_exception

    try:
        payload = jwt.decode(
            access_token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str | None = payload.get("sub")
        scope: str | None = payload.get("scope")

        if user_id is None or scope == "2fa_pending":
            raise credentials_exception
    except PyJWTError:
        raise credentials_exception

    user = db.get(User, int(user_id))
    if user is None:
        raise credentials_exception

    return user


def get_current_student_profile(
        current_user: Annotated[User, Depends(get_current_user)]
) -> StudentProfile:
    """
    Returns the profile of the logged student.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden to non student users"
        )
    return current_user.student_profile


CurrentUserDep: TypeAlias = Annotated[User, Depends(get_current_user)]

StudentDep: TypeAlias = Annotated[StudentProfile, Depends(get_current_student_profile)]


DbDep: TypeAlias = Annotated[Session, Depends(get_db)]
