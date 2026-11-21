"""
Resources:
- FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
"""

# from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sentence_transformers import SentenceTransformer
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.ratelimiting import limiter
from app.services.default_staff import create_default_staff

from .routers import (
    activity,
    admin,
    auth,
    companies,
    filters,
    friendship,
    interaction,
    offers,
    offers_management,
    password,
    profile,
    profile_picture,
    rgpd,
    students,
    users,
)
from app.api.geo.geo import generate_locations
from app.seed_offers import seed_job_offers

_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

class DummyMLModel:
    def encode(self, text):
        return [0.0] * 384

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    The lifespan function specifies actions performed:
    - before App Startup -> before 'yield'
    - after App Closing -> after 'yield'

    The ML model is loaded only once.
    """
    # The model must be loaded before seed_job_offers, which uses it
    # to compute the offers embeddings.
    app.state.ml_model = SentenceTransformer(_MODEL_NAME)
    # app.state.ml_model = DummyMLModel()
    await create_default_staff()
    companies.seed_companies()
    try:
        generate_locations()
    except Exception as e:
        print(f"[GEO] generate_locations error: {e}")
    try:
        seed_job_offers(app)
    except Exception as e:
        print(f"[SEED] seed_job_offers error: {e}")
    yield
    del app.state.ml_model

# app = FastAPI( a mettre pour la correction
#     docs_url=None,
#     redoc_url=None,
#     openapi_url=None,  # coupe aussi le schéma JSON brut
#     lifespan=lifespan,
# )

app = FastAPI(redirect_slashes=True, lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://localhost:2443"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(password.router)
app.include_router(admin.router)
app.include_router(offers_management.router)
app.include_router(rgpd.router)
app.include_router(interaction.router)
app.include_router(profile.router)
app.include_router(offers.router)
app.include_router(filters.router)
app.include_router(friendship.router)
app.include_router(students.router)
app.include_router(activity.router)
app.include_router(profile_picture.router)
app.include_router(companies.router)
