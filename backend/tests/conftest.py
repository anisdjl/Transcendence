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
os.environ.setdefault("SMTP_USER", "mock_user")
os.environ.setdefault("SMTP_PASSWORD", "mock_pass")
os.environ.setdefault("EMAIL_FROM", "test@example.com")
os.environ.setdefault("FRONTEND_URL", "http://localhost:3000")
os.environ.setdefault("UID_API_42", "mock_uid_42")
os.environ.setdefault("SECRETS_KEY_42", "mock_secret_42")

import sys
from unittest.mock import MagicMock

import sqlalchemy

_orig_create_engine = sqlalchemy.create_engine

def _fake_create_engine(url, *args, **kwargs):
    if "postgresql" in str(url):
        mock_engine = MagicMock()
        mock_conn = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_conn
        return mock_engine
    return _orig_create_engine(url, *args, **kwargs)

sqlalchemy.create_engine = _fake_create_engine

geo_mock = MagicMock()
sys.modules["app.api.geo.geo"] = geo_mock

import pyotp
import pytest
from app.database import get_db
from app.main import app
from app.models import Base, StudentProfile, User
from app.routers.auth import create_access_token, password_hash
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

sqlalchemy.create_engine = _orig_create_engine

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://test:test@127.0.0.1:55432/transcendance_test",
)
engine = sqlalchemy.create_engine(TEST_DATABASE_URL)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    try:
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    except OperationalError:
        pytest.exit(
            "Base de test injoignable : lancez `make test-db`.", returncode=1
        )

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session():
    """
    Chaque test tourne dans une transaction annulée à la fin.

    create_savepoint : les commit() des routes deviennent des savepoints et
    n'atteignent jamais la base.
    """
    connection = engine.connect()
    transaction = connection.begin()
    db = Session(
        bind=connection,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )
    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app, base_url="https://testserver")
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    user = User(
        login="teststudent",
        email="test@example.com",
        role="student",
        password_hash=password_hash.hash("AncienMotDePasse123!"),
        is_a2f_enabled=False,
        student_profile=StudentProfile(
            first_name="Test",
            last_name="Student",
            cursus=True,
            level=3.5,
            campus="Paris",
        ),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_user_2fa(db_session):
    secret = pyotp.random_base32()
    user = User(
        login="user2fa",
        email="user2fa@example.com",
        role="student",
        password_hash=password_hash.hash("Password2FA123!"),
        a2f=secret,
        is_a2f_enabled=True,
        student_profile=StudentProfile(
            first_name="TwoFA",
            last_name="User",
            cursus=True,
            level=4.2,
            campus="Paris",
        ),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user, secret


@pytest.fixture
def auth_cookies(test_user):
    token = create_access_token(data={"sub": str(test_user.id), "role": test_user.role})
    return {"access_token": token}


@pytest.fixture
def auth_headers(auth_cookies):
    return {"Cookie": f"access_token={auth_cookies['access_token']}"}
