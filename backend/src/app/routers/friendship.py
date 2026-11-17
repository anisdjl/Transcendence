"""
Frienship endpoints.
"""

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import and_, delete, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.dependencies import DbDep, StudentDep
from app.models.student import StudentProfile
from app.models.student_friendship import Friendship
from app.models.user import User
from app.schemas.friendship import FriendshipOut, StudentFriendOut, StudentPublicOut
from app.services.presence import manager

router = APIRouter(prefix="/api/friends", tags=["friends"])


def _to_friend_out(friend: StudentProfile, online: bool) -> StudentFriendOut:
    """
    Builds the friend schema from the ORM profile, adding the presence status.

    The status is a snapshot taken at request time; the websocket keeps it up to date.
    """
    return StudentFriendOut.model_validate(friend).model_copy(
        update={"status": "online" if online else "offline"}
    )


# Student profile route to add: GET /student-profile/{id} -> seen by its friends and other students

# GET /friends -> return a student's list of friends
# First name, Last name, Avatar, Online status, Campus, Level, Badges, XP (game)


@router.get("", response_model=list[StudentFriendOut])
def get_friends_list(profile: StudentDep, db: DbDep) -> list[StudentFriendOut]:

    stmt = (
        select(StudentProfile)
        .join(
            Friendship,
            or_(
                and_(
                    Friendship.student_a_id == profile.id,
                    Friendship.student_b_id == StudentProfile.id,
                ),
                and_(
                    Friendship.student_b_id == profile.id,
                    Friendship.student_a_id == StudentProfile.id,
                ),
            ),
        )
        .options(selectinload(StudentProfile.user))
        .order_by(Friendship.created_at.desc())
    )

    friends = db.scalars(stmt).all()

    online = manager.online_among({friend.id for friend in friends})

    return [_to_friend_out(friend, friend.id in online) for friend in friends]


# GET /friends/others -> return the students that are not friends with the logged one
# Must be declared before /{friend_id}, otherwise "others" is parsed as an int.
@router.get("/others", response_model=list[StudentPublicOut])
def get_non_friends_list(profile: StudentDep, db: DbDep) -> list[StudentPublicOut]:

    friend_a_ids = select(Friendship.student_b_id).where(
        Friendship.student_a_id == profile.id
    )
    friend_b_ids = select(Friendship.student_a_id).where(
        Friendship.student_b_id == profile.id
    )

    stmt = (
        select(StudentProfile)
        .join(StudentProfile.user)
        .where(
            StudentProfile.id != profile.id,
            StudentProfile.id.not_in(friend_a_ids),
            StudentProfile.id.not_in(friend_b_ids),
        )
        .options(selectinload(StudentProfile.user))
        .order_by(User.login)
    )

    return [StudentPublicOut.model_validate(s) for s in db.scalars(stmt).all()]


# Pertinent ou alors get student profile et info differente si ami ou non ?
# version 2: response_model=StudentFriendOut | StudentPublicOut
# Utiliser Schema.model_validate(profile)
# GET /friends/{id}
@router.get("/{friend_id}", response_model=StudentFriendOut)
def get_friend_by_id(
    friend_id: int, profile: StudentDep, db: DbDep
) -> StudentFriendOut:

    friendship = db.get(Friendship, sorted((profile.id, friend_id)))

    if friendship is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")

    friend_profile = db.get(StudentProfile, friend_id)

    if friend_profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")

    return _to_friend_out(friend_profile, manager.is_online(friend_id))


# POST /friends/{id} -> add a friendship with {id}
@router.post(
    "/{friend_id}", response_model=FriendshipOut, status_code=status.HTTP_201_CREATED
)
def add_friend_by_id(friend_id: int, profile: StudentDep, db: DbDep) -> FriendshipOut:

    if friend_id == profile.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A student can not be friend with itself.",
        )

    friend_profile = db.get(StudentProfile, friend_id)
    if friend_profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")

    student_a_id, student_b_id = sorted((profile.id, friend_id))

    friendship = db.get(Friendship, (student_a_id, student_b_id))
    if friendship is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="You are already friends."
        )

    new_friendship = Friendship(student_a_id=student_a_id, student_b_id=student_b_id)

    db.add(new_friendship)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="You are already friends."
        )

    db.refresh(new_friendship)

    return new_friendship


# DELETE /friends/{id} -> remove a friendship with {id}
@router.delete("/{friend_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_friendship(friend_id: int, profile: StudentDep, db: DbDep) -> Response:

    if friend_id == profile.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A student can not unfriend itself.",
        )

    student_a_id, student_b_id = sorted((profile.id, friend_id))

    deleted = db.scalar(
        delete(Friendship)
        .where(
            Friendship.student_a_id == student_a_id,
            Friendship.student_b_id == student_b_id,
        )
        .returning(Friendship.student_a_id)
    )
    db.commit()

    if deleted is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")

    return Response(status_code=status.HTTP_204_NO_CONTENT)
