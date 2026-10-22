"""
Routes definitions for events.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from app.database import DbSessionDep
from app.models import Event, JobOffer, User
from app.routers.users import get_current_user
from app.schemas.event import EventIn, EventOut
from app.reco import hooks

# Routes: POST 

router = APIRouter(
    prefix="/events", tags=["events"], responses={404: {"description": "Not found"}}
)

@router.post(
        "/",
        response_model=EventOut,
        status_code=status.HTTP_201_CREATED
        )
def save_event(
    event: EventIn,
    db: DbSessionDep,
    current_user: Annotated[User, Depends(get_current_user)]
) -> EventOut:

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can post offers related events",
        )

    db_event = Event(**event.model_dump())

    # Update user profile
    # hooks.on_new_event()
    
    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    return db_event


@router.get(
    "/{event_id}",
    response_model=EventOut,
    status_code=status.HTTP_404_NOT_FOUND
    )
def get_event_by_id(
    event_id: int,
    db: DbSessionDep,
    current_user:Annotated[User, Depends(get_current_user)]
) -> EventOut:

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can read an event",
        )

    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    if event.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed"
        )

    return event


@router.get(
    "/",
    response_model=list[EventOut],
    status_code=status.HTTP_404_NOT_FOUND
    )
def get_events(
    db: DbSessionDep,
    current_user:Annotated[User, Depends(get_current_user)]
) -> list[EventOut]:

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can read events",
        )

    event = db.get(Event, current_user.id)
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    if event.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed"
        )

    return event