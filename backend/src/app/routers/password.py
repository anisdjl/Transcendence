from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.orm import Session
from ..services.email import send_email_password_reset
from ..database import get_db
from ..models import User
from .auth import settings
from sqlalchemy import or_, select
from .users import UserProfileOut, get_current_user
from .auth import validate_password, password_hash, settings
import jwt
from datetime import datetime, timezone, timedelta
from jwt.exceptions import PyJWTError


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
    	raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different from current password")
	
    if validate_password(new_user_password.new_password) is False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character")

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
	expire = datetime.now(timezone.utc) + timedelta(minutes=15)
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
		background_tasks.add_task(send_email_password_reset, user.email. token)
	
	return {
      "message": (
          "Si cet email correspond à un compte, un lien de réinitialisation vous"
          " a été envoyé."
      )
    }