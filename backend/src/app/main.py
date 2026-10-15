"""
Resources:
- FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
"""
# from fastapi.responses import RedirectResponse

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer

from app.database import engine
from app.models import Base

from .routers import auth, password, users

_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

ml_models = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    The lifespan function specifies actions performed:
    - before App Startup -> before 'yield'
    - after App Closing -> after 'yield'

    The ML model is loaded only once.
    """

    ml_models[_MODEL_NAME] = SentenceTransformer(_MODEL_NAME)
    yield
    ml_models.clear()


app = FastAPI(lifespan=lifespan)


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
