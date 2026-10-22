"""
Routes definitions for events.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Event, JobOffer, User
from app.routers.users import get_current_user
from app.schemas.event import EventIn, EventOut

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
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
) -> EventOut:

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can post offers related events",
        )

    db_event = Event(**event.model_dump())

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
    db: Annotated[Session, Depends(get_db)],
    current_user:Annotated[User, Depends(get_current_user)]
) -> EventOut:

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can post offers related events",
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
    