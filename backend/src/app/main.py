from fastapi import FastAPI, HTTPException, Depends, Response, status
# from fastapi.responses import RedirectResponse
from typing import Any, Union, Annotated
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from .routers import users, items, admin, auth, password
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime, timedelta, timezone
import httpx
from app.database import engine, get_db
from app.models import Base

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from app.api.geo.geo import generate_locations



# generate_locations()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router)
app.include_router(password.router)