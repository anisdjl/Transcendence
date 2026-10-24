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

# Intercepte la connexion PostgreSQL au chargement du module app.database
_orig_create_engine = sqlalchemy.create_engine

def _fake_create_engine(url, *args, **kwargs):
    if "postgresql" in str(url):
        mock_engine = MagicMock()
        mock_conn = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_conn
        return mock_engine
    return _orig_create_engine(url, *args, **kwargs)

sqlalchemy.create_engine = _fake_create_engine

# Mock de generate_locations pour éviter les requêtes API/DB à l'import de app.main
geo_mock = MagicMock()
sys.modules["app.api.geo.geo"] = geo_mock

from fastapi.testclient import TestClient
import pyotp
import pytest
from sqlalchemy import BigInteger, create_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Permet l'autoincrémentation de l'ID BigInteger sur SQLite
@compiles(BigInteger, "sqlite")
def compile_big_int_sqlite(type_, compiler, **kw):
    return "INTEGER"

from app.database import get_db
from app.models import Base, StudentProfile, User
from app.main import app
from app.routers.auth import create_access_token, password_hash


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
    Base.metadata.create_all(
        bind=engine, tables=[User.__table__, StudentProfile.__table__]
    )
    yield
    Base.metadata.drop_all(
        bind=engine, tables=[StudentProfile.__table__, User.__table__]
    )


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
