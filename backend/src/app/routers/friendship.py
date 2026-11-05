"""
Frienship endpoints.
"""

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import and_, or_, select
from sqlalchemy.exc import IntegrityError

from app.dependencies import CurrentUserDep, DbDep, StudentDep
from app.models.student import StudentProfile
from app.models.student_friendship import Friendship
from app.reco import hooks
from app.schemas.friendship import StudentFriendOut, StudentPublicOut, FriendshipOut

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

    return db.scalar(
        select(StudentProfile)
        .where(StudentProfile.id == friend_id)
    )

# POST /friends/{id} -> add a friendship with {id}
@router.post("/{friend_id}", response_model=FriendshipOut, status_code=status.HTTP_201_CREATED)
def add_friend_by_id(
    friend_id: int,
    profile: StudentDep,
    db: DbDep
) -> FriendshipOut:

    friend_profile = db.get(StudentProfile, friend_id)
    if friend_profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found."
        )
    
    if friend_id == profile.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A student can not be friend with itself."
        )

    student_a_id, student_b_id = sorted((profile.id, friend_id))

    friendship = db.get(Friendship, (student_a_id, student_b_id))
    if friendship is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You are already friends."
        )

    new_friendship = Friendship(
        student_a_id=student_a_id,
        student_b_id=student_b_id
    )

    db.add(new_friendship)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You are already friends."
        )

    db.refresh(new_friendship)

    return new_friendship


# DELETE /friends/{id} -> remove a friendship with {id}