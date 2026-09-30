from os import environ

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

POSTGRES_USER = environ["POSTGRES_USER"]
POSTGRES_DB = environ["POSTGRES_DB"]
POSTGRES_PORT = environ.get("POSTGRES_PORT", "5432")

with open("/run/secrets/postgres_password") as f:
    POSTGRES_PASSWORD = f.read().strip()
    
DATABASE_URL = (f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@postgresql:{POSTGRES_PORT}/{POSTGRES_DB}")

engine = create_engine(DATABASE_URL)

session_local = sessionmaker(bind=engine ,autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

def get_db():
	db = session_local()
	try:
		yield db
	finally:
		db.close()