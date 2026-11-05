"""
Frienship endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import and_, or_, select

from app.dependencies import CurrentUserDep, DbDep, StudentDep
from app.models.student import StudentProfile
from app.models.student_friendship import Friendship
from app.reco import hooks
from app.schemas.friendship import StudentFriendOut, StudentPublicOut
from app.services.profile import _check_new_email, apply_student_profile_update

router = APIRouter(prefix="/friends", tags=["friends"])

# Student profile route to add: GET /student-profile/{id} -> seen by its friends and other students

# GET /friends -> return a student's list of friends
# First name, Last name, Avatar, Online status, Campus, Level, Badges, XP (game)

@router.get("", response_model=list[StudentFriendOut])
def get_friends_list(
    profile: StudentDep,
    db: DbDep
) -> list[StudentFriendOut]:

    stmt = (
        select(StudentProfile)
        .join(
            Friendship,
            or_(
                and_(Friendship.student_a_id == profile.id,
                     Friendship.student_b_id == StudentProfile.id),
                and_(Friendship.student_b_id == profile.id,
                     Friendship.student_a_id == StudentProfile.id)
            )
        )
        .order_by(Friendship.created_at.desc())
        )

    friends = db.scalars(stmt).all()

    return friends
    

    
# GET /friends/{id}

# POST /friends/{id} -> add a friendship with {id}

# DELETE /friends/{id} -> remove a friendship with {id}