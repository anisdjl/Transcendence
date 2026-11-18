"""
Student public profile endpoints.
"""

from fastapi import APIRouter, HTTPException, status

from app.dependencies import DbDep, StudentDep
from app.models.student import StudentProfile
from app.models.student_friendship import Friendship
from app.schemas.friendship import StudentFriendOut, StudentPublicOut
from app.services.presence import manager

router = APIRouter(prefix="/api/students", tags=["students"])


# GET /students/{id} -> profile seen by another student.
# Friends get the detailed version (StudentFriendOut), others the public one.
@router.get("/{student_id}", response_model=StudentFriendOut | StudentPublicOut)
def get_student_profile(
    student_id: int, profile: StudentDep, db: DbDep
) -> StudentFriendOut | StudentPublicOut:

    if student_id == profile.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Use /api/profile for your own profile.",
        )

    student = db.get(StudentProfile, student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")

    friendship = db.get(Friendship, sorted((profile.id, student_id)))
    if friendship is None:
        return StudentPublicOut.model_validate(student)

    return StudentFriendOut.model_validate(student).model_copy(
        update={"status": "online" if manager.is_online(student_id) else "offline"}
    )
