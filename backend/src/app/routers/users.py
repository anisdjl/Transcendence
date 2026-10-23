"""
Note Hugo:

Routes dont j'ai besoin:
    - POST "" -> cree un nouvel utilisateur -> encoding
    - PATCH -> modifie un utilisateur : OK
    - DELETE -> Supprime un utilisateur
    - GET "/{user_id}/recommendations" ->
    renvoie la liste des offres recommendees pour cet user
"""

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status, Response, Cookie
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import PyJWTError
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

# Adding ML hooks and recommend packs
from app.reco import hooks

from ..database import get_db
from ..models import User
from app.settings import settings

router = APIRouter(prefix="/api", tags=["profile"])


class StudentProfileUpdate(BaseModel):
    phone: str | None = None
    bio: str | None = None
    campus: str | None = Field(default=None, min_length=1)


class UserPofileUpdate(BaseModel):
    email: EmailStr | None = None
    student_update: StudentProfileUpdate | None = None


class StudentProfileOut(BaseModel):
    first_name: str
    last_name: str
    campus: str
    level: float
    cursus: bool
    phone: str | None = None
    bio: str | None = None

    model_config = ConfigDict(from_attributes=True)


class UserProfileOut(BaseModel):
    id: int
    login: str
    email: EmailStr
    role: str
    status: str
    student_profile: StudentProfileOut | None = None

    model_config = ConfigDict(from_attributes=True)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    access_token: str | None = Cookie(default=None), db: Session = Depends(get_db)
) -> User:
    credentials_execption = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not access_token:
        raise credentials_execption

    try:
        payload = jwt.decode(
            access_token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str | None = payload.get("sub")
        scope: str | None = payload.get("scope")

        if user_id is None or scope == "2fa_pending":
            raise credentials_execption
    except PyJWTError:
        raise credentials_execption

    user = db.get(User, int(user_id))
    if user is None:
        raise credentials_execption

    return user


@router.get("/profile", response_model=UserProfileOut)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/profile/edit", response_model=UserProfileOut)
def update_profile(
    request: Request,
    user: UserPofileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    update_data = user.model_dump(exclude_unset=True)

    profile_stud_data = update_data.pop("student_update", None)
    # pop va chercher student_update dans la liste et le pop en le return,
    # et return none si il ne trouve rien

    if "email" in update_data and update_data["email"] is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be set to NULL",
        )

    if (
        profile_stud_data is not None
        and "campus" in profile_stud_data
        and profile_stud_data["campus"] is None
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campus cannot be set to NULL",
        )

    if "email" in update_data and update_data["email"] != current_user.email:
        existing_email = db.execute(
            select(User).where(User.email == update_data["email"])
        ).scalar_one_or_none()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email already used"
            )

    for key, value in update_data.items():
        setattr(current_user, key, value)

    if profile_stud_data is not None:
        if current_user.student_profile is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Staff accounts do not have\
 a student profile to update",
            )
        for key, value in profile_stud_data.items():
            setattr(current_user.student_profile, key, value)

    if current_user.role == "student":
        hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(current_user)
    return current_user
