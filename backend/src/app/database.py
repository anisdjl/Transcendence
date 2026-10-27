from typing import Annotated, TypeAlias

from fastapi import Depends
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.settings import settings

DATABASE_URL = f"postgresql+psycopg://{settings.postgres_user}:\
{settings.postgres_password}@postgresql:{settings.postgres_port}/{settings.postgres_db}"

engine = create_engine(DATABASE_URL)

# Activate pgvector extension
with engine.connect() as conn:
    conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    conn.commit()

session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# ? : Base = declarative_base()


def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()


# Alias for the db session
DbSessionDep: TypeAlias = Annotated[Session, Depends(get_db)]
