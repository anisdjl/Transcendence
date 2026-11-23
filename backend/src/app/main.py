"""
Resources:
- FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
"""

# from fastapi.responses import RedirectResponse
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sentence_transformers import SentenceTransformer
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.geo.geo import generate_locations
from app.ratelimiting import limiter
from app.seed_offers import seed_job_offers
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
<<<<<<< HEAD
    files
=======
    files,
>>>>>>> origin/main
)

_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
STARTUP_STARTING = "starting"
STARTUP_READY = "ready"
STARTUP_ERROR = "error"

HEALTH_PATH = "/api/health"


def get_startup_status(app: FastAPI) -> str:
    return getattr(app.state, "startup_status", STARTUP_READY)


def _load_model_and_seed(app: FastAPI) -> None:
    """
    Slow startup steps, run in a worker thread.

    The model must be loaded before seed_job_offers, which uses it
    to compute the offers embeddings. Seed failures are only logged,
    a model failure is raised.
    """
    app.state.ml_model = SentenceTransformer(_MODEL_NAME)
    try:
        generate_locations()
    except Exception as e:
        print(f"[GEO] generate_locations error: {e}")
    try:
        seed_job_offers(app)
    except Exception as e:
        print(f"[SEED] seed_job_offers error: {e}")


async def _background_startup(app: FastAPI) -> None:
    try:
        await asyncio.to_thread(_load_model_and_seed, app)
    except Exception as e:
        print(f"[STARTUP] model loading error: {e}")
        app.state.startup_status = STARTUP_ERROR
        return
    app.state.startup_status = STARTUP_READY
    print("[STARTUP] ✅ model loaded, server ready")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    The lifespan function specifies actions performed:
    - before App Startup -> before 'yield'
    - after App Closing -> after 'yield'

    The server accepts requests right away: the ML model (loaded only once)
    and the offers seed run in the background. Until they are done, every
    route except /api/health answers 503.
    """
    app.state.startup_status = STARTUP_STARTING
    app.state.ml_model = None
    await create_default_staff()
    companies.seed_companies()
    startup_task = asyncio.create_task(_background_startup(app))
    yield
    startup_task.cancel()
    del app.state.ml_model

app = FastAPI(redirect_slashes=True, lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.middleware("http")
async def block_until_ready(request: Request, call_next):
    """Answers 503 on every route but /api/health while the server starts."""
    status = get_startup_status(request.app)
    if status != STARTUP_READY and request.url.path != HEALTH_PATH:
        return JSONResponse(
            status_code=503,
            content={"detail": f"Server {status}"},
            headers={"Retry-After": "5"},
        )
    return await call_next(request)


@app.get(HEALTH_PATH, tags=["health"])
def health(request: Request) -> JSONResponse:
    """
    Tells whether the server is ready.

    200 ready, 503 starting (model loading), 500 startup failed.
    """
    status = get_startup_status(request.app)
    status_codes = {STARTUP_READY: 200, STARTUP_STARTING: 503, STARTUP_ERROR: 500}
    return JSONResponse(status_code=status_codes[status], content={"status": status})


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
app.include_router(files.router)
app.include_router(companies.router)
app.include_router(files.router)
