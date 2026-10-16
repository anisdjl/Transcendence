import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=env_path)

# En secours absolu si une variable manque, on met des mocks UNIQUEMENT en mémoire de process
os.environ.setdefault("POSTGRES_USER", "postgres")
os.environ.setdefault("POSTGRES_PASSWORD", "postgres")
os.environ.setdefault("POSTGRES_DB", "test_db")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("SECRET_KEY", "temporary-testing-secret-key-32chars")


from unittest.mock import MagicMock
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.auth.password_hash import password_hash


# Base SQLite en mémoire
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)


@pytest.fixture(autouse=True)
def setup_database():
  Base.metadata.create_all(bind=engine)
  yield
  Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
  db = TestingSessionLocal()
  try:
    yield db
  finally:
    db.close()


@pytest.fixture
def client(db_session):
  def override_get_db():
    try:
      yield db_session
    finally:
      pass

  app.dependency_overrides[get_db] = override_get_db
  yield TestClient(app)
  app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
  user = User(
      email="test@example.com",
      password_hash=password_hash.hash("AncienMotDePasse123!"),
  )
  db_session.add(user)
  db_session.commit()
  db_session.refresh(user)
  return user