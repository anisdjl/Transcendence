
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.settings import settings
from app.services.vault_client import get_vault_db_secrets

vault_secrets_db = get_vault_db_secrets()
DATABASE_URL = f"postgresql+psycopg://{vault_secrets_db.username}:\
{vault_secrets_db.password}@postgresql:{settings.postgres_port}/{settings.postgres_db}"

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
