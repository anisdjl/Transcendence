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
from fastapi import APIRouter, Cookie, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import PyJWTError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.users import UserOut
from app.settings import settings

router = APIRouter(prefix="/profile", tags=["profile"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


@router.get("/profile", response_model=UserOut)
def get_profile(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user
