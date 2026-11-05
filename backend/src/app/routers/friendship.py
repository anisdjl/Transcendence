"""
Frienship endpoints.
"""

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import and_, or_, select

from app.dependencies import CurrentUserDep, DbDep, StudentDep
from app.models.student import StudentProfile
from app.models.student_friendship import Friendship
from app.reco import hooks
from app.schemas.friendship import StudentFriendOut, StudentPublicOut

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
    

# Pertinent ou alors get student profile et info differente si ami ou non ? 
# version 2: response_model=StudentFriendOut | StudentPublicOut
# Utiliser Schema.model_validate(profile)
# GET /friends/{id}
@router.get("/{friend_id}", response_model=StudentFriendOut)
def get_friend_by_id(
    friend_id: int,
    profile: StudentDep,
    db: DbDep
) -> StudentFriendOut:

    friend = db.get(Friendship, sorted((profile.id, friend_id)))

    if friend is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found."
        )

    return friend

# POST /friends/{id} -> add a friendship with {id}

# DELETE /friends/{id} -> remove a friendship with {id}