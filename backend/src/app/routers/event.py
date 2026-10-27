"""
Routes definitions for events.
"""

from fastapi import APIRouter

# Routes: POST

router = APIRouter(
    prefix="/events", tags=["events"], responses={404: {"description": "Not found"}}
)


@router.post("/")
def save_event():
    pass
