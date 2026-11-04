from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Request, status, Response, BackgroundTasks, Cookie
from app.database import get_db
from ..dependencies import get_current_user
from ..models import User
from sqlalchemy.orm import Session
import json
from typing import Annotated
from fastapi.encoders import jsonable_encoder
from datetime import UTC, datetime, timedelta
import jwt
from .auth import settings
from ..services.email import send_email_delete
from jwt.exceptions import PyJWTError

router = APIRouter(prefix="/api/gdpr", tags=["rgpd"])

@router.get("/export")
def export_data(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]):
    data = {
        "user_profile" : {
            "id": user.id,
            "login": user.login,
            "email": user.email,
            "a2f_enabled": user.is_a2f_enabled,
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
            "min_salary": user.student_profile.min_salary,
            "accepted_remote": user.student_profile.accepted_remote_levels,
            "contract_types": user.student_profile.contract_types,
            "location_preferences": user.student_profile.location_preferences,
            "work_experiences": user.student_profile.work_experiences,
            "education": user.student_profile.education,
            "skills": user.student_profile.skills,
            "created_at": user.student_profile.created_at,
            "updated_at": user.student_profile.updated_at,
            "interactions": user.student_profile.interactions,
            "nb_interactions": user.student_profile.nb_interactions,
            "pref_embeddings": user.student_profile.pref_embedding,
            "inter_embeddings": user.student_profile.inter_embedding,
            "embeddings": user.student_profile.embedding,
        } if user.student_profile else None,
    }

    safe_data = jsonable_encoder(data)
    content = json.dumps(safe_data, indent=2, ensure_ascii=False)

    return Response(
        content=content,
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=export_gdpr_{user.id}.json"
        }
    )

def create_token_delete(user: User) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=15)
    payload = {
        "sub": str(user.id),
        "exp": expire,
        "type": "delete-data",
    }
    dynamic_secret = f"{settings.secret_key}{user.password_hash}"
    return jwt.encode(payload, dynamic_secret, algorithm=settings.algorithm)

@router.post("/delete-data")
def delete_user_data(user: Annotated[User, Depends(get_current_user)], background_tasks: BackgroundTasks):
    token = create_token_delete(user)
    background_tasks.add_task(send_email_delete, user.email, token)

    return {
        "message": {
            "Email has been sent successfully !"
        }
    }

@router.post("/confirm-delete-data")
def confirm_delete(response: Response, payload: str, user: Annotated[User, Depends(get_current_user)]):
    invalid_token_error = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid or expired token",
    )
    try:
        unverified = jwt.decode(payload, options={"verify_signature": False})
        token_type = unverified.get("type")
        if token_type != "delete-data":
            raise invalid_token_error

    except PyJWTError:
        raise invalid_token_error

    dynamic_secret = f"{settings.secret_key}{user.password_hash}"
    try:
        jwt.decode(payload, dynamic_secret, algorithms=[settings.algorithm])
    except PyJWTError:
        raise invalid_token_error
    
    # ici faire les suppressions

    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="lax",
        secure=True,
    )

    return {
        "message": "deleted data successfully"
    }