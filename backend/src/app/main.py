"""
Resources:
- FastAPI lifespan: https://fastapi.tiangolo.com/advanced/events/
"""
# from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.geo.geo import generate_locations
from app.ratelimiting import limiter
from app.services.vault_client import get_vault_db_secrets, get_vault_secrets_async
from .models.user import User
from app.routers.auth import password_hash

from .ratelimiting import limiter
from .routers import (
    activity,
    admin,
    auth,
    filters,
    friendship,
    interaction,
    offers,
    password,
    profile,
    rgpd,
    users,
)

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
    vault_db = get_vault_db_secrets()
    db_url = f"postgresql+asyncpg://{vault_db.username}:{vault_db.password}@postgresql:5432/db_transcendance"

    vault_secrets = await get_vault_secrets_async()
    engine = create_async_engine(db_url, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as session:
        query = select(User).where(User.role == "staff")
        result = await session.execute(query)
        admin_exists = result.scalars().first()

        if not admin_exists:
            hashed_password = password_hash.hash(vault_secrets.admin_password)
            new_admin = User(
                login="elf404",
                email="job.board.42.tr@gmail.com",
                password_hash=hashed_password,
                role="staff",
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            session.add(new_admin)
            await session.commit()
            print("[INFO] Admin create")
        else:
            print("[INFO] Admin already create")

    # app.state.ml_model = SentenceTransformer(_MODEL_NAME)
    yield
    # del app.state.ml_model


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
app.include_router(rgpd.router)
app.include_router(interaction.router)
app.include_router(profile.router)
app.include_router(offers.router)
app.include_router(filters.router)
app.include_router(friendship.router)
app.include_router(activity.router)
