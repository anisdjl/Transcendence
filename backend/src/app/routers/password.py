from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy.orm import Session
from ..database import get_db
from fastapi.security import OAuth2PasswordBearer
import jwt
from jwt.exceptions import PyJWTError
from ..models import User
from .auth import settings
from sqlalchemy import or_, select
from .users import UserProfileOut, get_current_user

router = APIRouter(prefix="/api", tags=["pasword"])


class ChangePassword(BaseModel):
	current_password: str
	new_password: str = Field(min_length=8)

@router.pathc("/profile/password", response_model=UserProfileOut)
def change_password(new_user_password: ChangePassword, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	