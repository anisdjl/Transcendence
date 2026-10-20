from datetime import UTC, datetime, timedelta

import jwt
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from jwt.exceptions import PyJWTError
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..services.email import send_email_password_reset
from .auth import password_hash, settings, validate_password
from .users import get_current_user

router = APIRouter(prefix="/api", tags=["pasword"])


class ChangePassword(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class ForgetPaswword(BaseModel):
    email: EmailStr


class ResetPassword(BaseModel):
    token: str
    new_password: str = Field(min_length=8)


@router.patch("/profile/password", status_code=status.HTTP_200_OK)
def change_password(
    new_user_password: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not password_hash.verify(
        new_user_password.current_password, current_user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid current password"
        )

    if new_user_password.current_password == new_user_password.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password",
        )

    if validate_password(new_user_password.new_password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character",
        )

    if validate_password(new_user_password.new_password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character",
        )

    current_user.password_hash = password_hash.hash(new_user_password.new_password)

    db.commit()
    print(current_user.password_hash)
    return {"Message": "Password updated successfully"}


def create_reset_token(user: User) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=15)
    payload = {
        "sub": str(user.id),
        "exp": expire,
        "type": "reset_password",
    }
    dynamic_secret = f"{settings.secret_key}{user.password_hash}"
    return jwt.encode(payload, dynamic_secret, algorithm=settings.algorithm)


@router.post("/profile/forget-password", status_code=status.HTTP_200_OK)
def forget_password(
    payload: ForgetPaswword,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    user = db.execute(
        select(User).where(User.email == payload.email)
    ).scalar_one_or_none()

    if user:
        token = create_reset_token(user)
        background_tasks.add_task(send_email_password_reset, user.email, token)

    return {
        "message": (
            "If this email corresponds to an account, a reset link will be sent to you."
            "has been sent. "
        )
    }


@router.post("/profile/reset-password")
def reset_password(payload: ResetPassword, db: Session = Depends(get_db)):
    invalid_token_error = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid or expired token",
    )

    """we first try to find the user in the database without checking the token"""
    try:
        unverified = jwt.decode(payload.token, options={"verify_signature": False})
        user_id = unverified.get("sub")
        token_type = unverified.get("type")
        if not user_id or token_type != "reset_password":
            raise invalid_token_error

    except PyJWTError:
        raise invalid_token_error

    """we find the user"""
    user = db.get(User, int(user_id))
    if not user:
        raise invalid_token_error

    """only now we check if the token is valid"""
    dynamic_secret = f"{settings.secret_key}{user.password_hash}"
    try:
        jwt.decode(payload.token, dynamic_secret, algorithms=[settings.algorithm])
    except PyJWTError:
        raise invalid_token_error

    if password_hash.verify(payload.new_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The new password must be different than the old one",
        )

    if validate_password(payload.new_password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character",
        )

    user.password_hash = password_hash.hash(payload.new_password)
    db.commit()

    return {"Message": "password changed successfully"}
