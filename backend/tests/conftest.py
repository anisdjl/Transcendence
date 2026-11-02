import hashlib
import os
from datetime import UTC, date, datetime, timedelta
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

import numpy as np
import pyotp
import pytest
from app.database import get_db
from app.main import app
from app.models import (
    Base,
    Company,
    ContractType,
    Department,
    JobOffer,
    Location,
    Region,
    Skill,
    StudentProfile,
    User,
)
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


class FakeEmbeddingModel:
    dimension = 384

    def __init__(self):
        self.calls: list[str] = []

    def encode(self, sentence: str) -> np.ndarray:
        self.calls.append(sentence)
        seed = int.from_bytes(hashlib.sha256(sentence.encode()).digest()[:8], "big")
        vector = np.random.default_rng(seed).normal(size=self.dimension)
        return (vector / np.linalg.norm(vector)).astype(np.float32)


@pytest.fixture(autouse=True)
def ml_model():
    model = FakeEmbeddingModel()
    app.state.ml_model = model
    yield model
    del app.state.ml_model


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
def staff_user(db_session):
    user = User(
        login="teststaff",
        email="staff@example.com",
        role="staff",
        password_hash=password_hash.hash("MotDePasseStaff123!"),
        is_a2f_enabled=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def other_student(db_session):
    user = User(
        login="otherstudent",
        email="other@example.com",
        role="student",
        password_hash=password_hash.hash("MotDePasseAutre123!"),
        is_a2f_enabled=False,
        student_profile=StudentProfile(
            first_name="Other",
            last_name="Student",
            cursus=True,
            level=2.1,
            campus="Lyon",
        ),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def company(db_session):
    item = Company(
        name="Test Company",
        siren="123456789",
        url_website="https://example.com",
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    return item


@pytest.fixture
def location(db_session):
    item = Location(
        code_insee="75056",
        code_postal="75001",
        name="Paris",
        department=Department(
            code="75",
            name="Paris",
            region=Region(code="11", name="Ile-de-France"),
        ),
    )
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    return item


@pytest.fixture
def skill(db_session):
    item = Skill(name="Python", slug="python")
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    return item


@pytest.fixture
def contract_type(db_session):
    item = ContractType(name="Stage")
    db_session.add(item)
    db_session.commit()
    db_session.refresh(item)
    return item


@pytest.fixture
def make_offer(db_session, company, location):
    def _make_offer(**overrides) -> JobOffer:
        values = {
            "company_id": company.id,
            "location_id": location.id,
            "title": "Developpeur Python",
            "description": "Developpement d'une API FastAPI.",
            "application_url": "https://example.com/apply",
            "start_date": date.today() + timedelta(days=30),
            "published_at": datetime.now(UTC) - timedelta(days=1),
            "is_confirmed": True,
            **overrides,
        }
        offer = JobOffer(**values)
        db_session.add(offer)
        db_session.commit()
        db_session.refresh(offer)
        return offer

    return _make_offer


def _cookies_for(user: User) -> dict[str, str]:
    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {"access_token": token}


@pytest.fixture
def auth_cookies(test_user):
    return _cookies_for(test_user)


@pytest.fixture
def staff_cookies(staff_user):
    return _cookies_for(staff_user)


@pytest.fixture
def other_student_cookies(other_student):
    return _cookies_for(other_student)


@pytest.fixture
def student_client(client, auth_cookies):
    client.cookies.set("access_token", auth_cookies["access_token"])
    return client


@pytest.fixture
def staff_client(client, staff_cookies):
    client.cookies.set("access_token", staff_cookies["access_token"])
    return client


@pytest.fixture
def db_engine():
    """
    Pour les tests de concurrence, qui ont besoin de vraies transactions.

    Contrairement à db_session, rien n'est annulé : le test nettoie ses données.
    """
    return engine


@pytest.fixture
def auth_headers(auth_cookies):
    return {"Cookie": f"access_token={auth_cookies['access_token']}"}
