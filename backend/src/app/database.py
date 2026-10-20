from os import environ

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def get_secret(file_path: str):
    try:
        with open(file_path, "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        raise RuntimeError(f"erreur : secret introuvable : {file_path}")

POSTGRES_USER = get_secret("/app/secrets/postgres_user.txt")
POSTGRES_PASSWORD = get_secret("/app/secrets/postgres_password.txt")

POSTGRES_DB = environ.get("POSTGRES_DB", "db_transcendance")
POSTGRES_PORT = environ.get("POSTGRES_PORT", "5432")
POSTGRES_HOST = environ.get("POSTGRES_HOST", "postgresql")

DATABASE_URL = f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

DATABASE_URL = f"postgresql+psycopg://{POSTGRES_USER}:\
{POSTGRES_PASSWORD}@postgresql:{POSTGRES_PORT}/{POSTGRES_DB}"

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
