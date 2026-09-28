<<<<<<< HEAD
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine

=======
import os
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


POSTGRES_USER = os.environ["POSTGRES_USER"]
POSTGRES_DB = os.environ["POSTGRES_DB"]
POSTGRES_PORT = os.environ.get("POSTGRES_PORT", "5432")

with open("/run/secrets/postgres_password") as f:
    POSTGRES_PASSWORD = f.read().strip()

DATABASE_URL = (f"postgresql+psycog://{POSTGRES_USER}:{POSTGRES_PASSWORD}@postgresql:{POSTGRES_PORT}/{POSTGRES_DB}")

engine = create_engine(DATABASE_URL)

session_local = sessionmaker(bind=engine ,autoflush=False, autocommit=False)

Base = declarative_base()

def get_db():
	db = session_local()
	try:
		yield db
	finally:
		db.close()
>>>>>>> refs/rewritten/origin-feature-database
