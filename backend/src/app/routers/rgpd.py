import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

import jwt
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.encoders import jsonable_encoder
from jwt.exceptions import PyJWTError
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database import get_db

from ..dependencies import get_current_user
from ..models import StudentProfile, User
from ..ratelimiting import limiter
from ..services.email import (
    send_email_confirm_delete,
    send_email_delete,
    send_email_export,
)
from ..services.profile_picture import remove_profile_picture_file
from .auth import settings

router = APIRouter(prefix="/api/gdpr", tags=["rgpd"])


@router.get("/export")
@limiter.limit("10/minute")
def export_data(
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    data = {
        "user_profile": {
            "id": user.id,
            "profile_picture": user.profile_picture,
            "login": user.login,
            "email": user.email,
            "a2f_enabled": user.is_a2f_enabled,
            "status": user.status,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
        },
        "student_profile": (
            {
                "first_name": user.student_profile.first_name,
                "last_name": user.student_profile.last_name,
                "phone": user.student_profile.phone,
                "bio": user.student_profile.bio,
                "level": user.student_profile.level,
                "cursus": user.student_profile.cursus,
                "campus": user.student_profile.campus,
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
            }
            if user.student_profile
            else None
        ),
    }

    safe_data = jsonable_encoder(data)
    content = json.dumps(safe_data, indent=2, ensure_ascii=False)

    background_tasks.add_task(send_email_export, user.email, content, user.id)

    return Response(
        content=content,
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=export_gdpr_{user.id}.json"
        },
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
@limiter.limit("10/minute")
def delete_user_data(
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks,
):
    token = create_token_delete(user)
    background_tasks.add_task(send_email_delete, user.email, token)

    return {"message": {"Email has been sent successfully !"}}


@router.post("/confirm-delete-data")
@limiter.limit("10/minute")
def confirm_delete(
    request: Request,
    response: Response,
    payload: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    background_tasks: BackgroundTasks,
):
    invalid_token_error = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid or expired token",
    )
    try:
        unverified = jwt.decode(payload, options={"verify_signature": False})
        if unverified.get("type") != "delete-data" or unverified.get("sub") != str(
            user.id
        ):
            raise invalid_token_error

    except PyJWTError:
        raise invalid_token_error

    dynamic_secret = f"{settings.secret_key}{user.password_hash}"
    try:
        jwt.decode(payload, dynamic_secret, algorithms=[settings.algorithm])
    except PyJWTError:
        raise invalid_token_error

    cv_path = db.scalar(
        select(StudentProfile.cv_file).where(StudentProfile.user_id == user.id)
    )

    tmp_eamil = user.email
    profile_picture = user.profile_picture

    db.execute(delete(User).where(User.id == user.id))
    db.commit()

    if cv_path:
        full_cv_path = Path("/app/downloads/cv") / Path(cv_path).name
        try:
            full_cv_path.unlink(missing_ok=True)
        except OSError:
            pass

    remove_profile_picture_file(profile_picture)

    background_tasks.add_task(send_email_confirm_delete, tmp_eamil)

    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="lax",
        secure=True,
    )

    return {"message": "deleted data successfully"}
