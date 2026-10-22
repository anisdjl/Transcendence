"""
Routes definitions for events.
"""

from fastapi import FastAPI, APIRouter, HTTPException
from app.models.even import Event

# Routes: POST 

router = APIRouter(
    prefix="/events", tags=["events"], responses={404: {"description": "Not found"}}
)

@router.post("/")
def save_event():
    pass