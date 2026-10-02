from fastapi import FastAPI

import app.models
from app.database import engine
from app.base import Base

app = FastAPI()

Base.metadata.create_all(bind=engine)