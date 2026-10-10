from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr
from sqlalchemy.orm import Session
from ..database import get_db
from fastapi.security import OAuth2PasswordBearer
import jwt
from jwt.exceptions import PyJWTError
from ..models import User
from .auth import settings
from sqlalchemy import or_

router = APIRouter(prefix="/api", tags=["profile"])


class StudentProfileOut(BaseModel):
    first_name: str
    last_name: str
    login: str
    email: EmailStr
    campus: str
    level: float
    cursus: bool
    # phone_number: str | None = None

    model_config = ConfigDict(from_attribute=True)

class UserProfileOut(BaseModel):
    id: int
    login: str
    email: EmailStr
    role: str
    status: str
    # created_at: datetime
    stud_profile: StudentProfileOut | None = None # un truc bizzare se passe ici

    model_config = ConfigDict(from_attribute=True)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_execption = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        user_id: str | None = payload.get("sub")

        if user_id is None:
            raise credentials_execption
    except PyJWTError:
        raise credentials_execption
    
    user = db.get(User, int(user_id))
    if user is None:
        raise credentials_execption
    
    return user

@router.get("/profile", response_model=UserProfileOut)
async def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

