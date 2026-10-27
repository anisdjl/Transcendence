"""
Resources:
- FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
"""
# from fastapi.responses import RedirectResponse

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer

from app.api.geo.geo import generate_locations
from app.database import engine
from app.models import Base
from app.api.geo.geo import generate_locations
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from .ratelimiting import limiter
from app.api.alternance.alternance import alternance_sync

from .routers import auth, offers, password, users, event

_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

generate_locations()
# alternance_sync()

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """
#     The lifespan function specifies actions performed:
#     - before App Startup -> before 'yield'
#     - after App Closing -> after 'yield'

#     The ML model is loaded only once.
#     """

#     app.state.ml_model = SentenceTransformer(_MODEL_NAME)
#     yield
#     del app.state.ml_model


app = FastAPI(redirect_slashes=True)#, lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router)
app.include_router(password.router)
app.include_router(offers.router, prefix="/api")
app.include_router(event.router, prefix="/api")
