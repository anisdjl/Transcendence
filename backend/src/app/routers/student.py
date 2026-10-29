"""
Endpoints for student profile.
"""
from typing import TypeAlias
from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.routers.users import get_current_user

router = APIRouter(prefix="/student-profile", tags=["student-profile"])

StudentDep: TypeAlias = Annotated[StudentProfile, Depends(get_current_student_profile)]
DbDep = Annotated[Session, Depends(get_db)]

# CORE
# GET /{id}
# PATCH /{id}

# HELPERS
# GET /work-experiences
# POST /work-experiences
# PATCH /work-experiences/{id}
# DELETE /work-experiences/{id}

# GET /education
# POST /education
# PATCH /education/{id}
# DELETE /education/{id}
@router.delete("/education/{id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_education(
    education_id: int,
    profile: StudentDep,
    db: DbDep
) -> Response:
    return Response()
