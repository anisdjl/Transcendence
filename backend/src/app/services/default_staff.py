from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.user import User
from app.routers.auth import password_hash
from app.services.vault_client import get_vault_db_secrets, get_vault_secrets_async


async def create_default_staff():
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
