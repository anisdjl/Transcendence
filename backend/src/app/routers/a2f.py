from pydantic import APIRouter, HTTPException, status
from ..database import get_db, Base