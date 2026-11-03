from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Annotated, Request, status
from app.database import get_db
from .users import get_current_user
from ..models import User
from sqlalchemy.orm import Session
import json

router = APIRouter(prefix="/api/gdpr", tags=["rgpd"])

@router.get("/export")
def export_data(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends[get_db]]):
    data = {
        "user_profile" : {
            "id": user.id,
            "login": user.login,
            "email": user.email,
            "a2f_enabled": user.a2f_enabled,
            "status": user.status,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
        },
        "student_profile": {
            "first_name": user.student_profile.first_name,
            "last_name": user.student_profile.last_name,
            "phone": user.student_profile.phone,
            "bio": user.student_profile.bio,
            "level": user.student_profile.level,
            "cursus": user.student_profile.cursus,
            "campus": user.student_profile.campus,
            # "cv_file": 
            "desired_role": user.student_profile.desired_roles,
        } if user.student_profile else None
    }