"""
Note Hugo:

Routes dont j'ai besoin:
    - POST "" -> cree un nouvel utilisateur -> encoding
    - PATCH -> modifie un utilisateur : OK
    - DELETE -> Supprime un utilisateur
    - GET "/{user_id}/recommendations" ->
    renvoie la liste des offres recommendees pour cet user
"""

from typing import Annotated

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import PyJWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Skill, StudentSkill, User
from app.reco import hooks
from app.schemas.student import StudentProfile, StudentProfileOut, StudentProfileUpdate
from app.schemas.users import UserOut, UserUpdate
from app.settings import settings

router = APIRouter(prefix="/api", tags=["profile"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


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


@router.get("/profile", response_model=UserOut)
def get_profile(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user


def apply_student_profile_update(
        db: Session,
        profile: StudentProfile,
        update: StudentProfileUpdate) -> None:
    """
    - Refuse Null on not null columns
    - relationships (skills, education...)
    - setattr for simple fields
    """
    data = update.model_dump(exclude_unset=True,
                             exclude={"contract_types",
                                      "location_preferences",
                                      "work_experiences",
                                      "education",
                                      "skills"})

    NON_NULLABLE = {'first_name', 'last_name', 'level',
                    'cursus', 'campus', 'desired_roles'}

    for item in NON_NULLABLE:
        if item in data and data[item] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="{item} cannot be set to null"
            )
    
@router.patch("/profile/edit",
              response_model=UserOut)
def update_profile(
    request: Request,
    user: UserUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    # Update the user part first

    user_update = user.model_dump(exclude_unset=True, exclude={"student_update"})

    if "email" in user_update and user_update["email"] is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be set to NULL",
        )
    if "email" in user_update and user_update["email"] != current_user.email:
        existing_email = db.execute(
            select(User).where(User.email == user_update["email"])
        ).scalar_one_or_none()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email already used"
            )
    for key, value in user_update.items():
        setattr(current_user, key, value)

    # Update the student part if needed
    # user.student_update is the Pydantic object

    if user.student_update is not None:
        if current_user.student_profile is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Staff accounts do not have\
 a student profile to update",
            )
        apply_student_profile_update(
            db, current_user.student_profile, user.student_update
        )

    if current_user.role == "student":
        hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(current_user)
    return current_user
