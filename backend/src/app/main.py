"""
Resources:
- FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
"""
# from fastapi.responses import RedirectResponse

from contextlib import asynccontextmanager

from backend.src.app.routers.profile import education, student, work_experiences
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.geo.geo import generate_locations
from app.ratelimiting import limiter
from .routers import admin, auth, offers, password, profile

_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

generate_locations()
# alternance_sync()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    The lifespan function specifies actions performed:
    - before App Startup -> before 'yield'
    - after App Closing -> after 'yield'

    The ML model is loaded only once.
    """

    app.state.ml_model = SentenceTransformer(_MODEL_NAME)
    yield
    del app.state.ml_model


app = FastAPI(redirect_slashes=True, lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api", tags=["api"])

api_router.include_router(auth.router)
api_router.include_router(password.router)
api_router.include_router(admin.router)
# api_router.include_router(users.router)
api_router.include_router(profile.router)
api_router.include_router(offers.router)

app.include_router(api_router.router)
