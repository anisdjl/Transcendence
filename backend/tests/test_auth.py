import jwt
from unittest.mock import AsyncMock, patch
import pytest
from sqlalchemy import select
from app.models import StudentProfile, User
from app.settings import settings
from app.routers.auth import (
    check_email,
    check_login,
    create_access_token,
    password_hash,
    validate_password,
)


# ==========================================
# 1. Tests unitaires des fonctions utilitaires
# ==========================================

def test_validate_password():
    # Mot de passe valide (majuscule, minuscule, chiffre, caractère spécial, >= 8 caractères)
    assert validate_password("ValidPassword123!") is True
    assert validate_password("SuperSecret#2026") is True

    # Invalides
    assert validate_password("short1!") is False  # Trop court (< 8)
    assert validate_password("alllowercase123!") is False  # Pas de majuscule
    assert validate_password("ALLUPPERCASE123!") is False  # Pas de minuscule
    assert validate_password("NoDigitsHere!abc") is False  # Pas de chiffre
    assert validate_password("NoSpecialChar1234") is False  # Pas de caractère spécial


def test_check_email(db_session, test_user):
    # Email existant
    found = check_email(test_user.email, db_session)
    assert found is not None
    assert found.id == test_user.id

    # Email inexistant
    not_found = check_email("nonexistent@example.com", db_session)
    assert not_found is None


def test_check_login(db_session, test_user):
    # Login existant
    found = check_login(test_user.login, db_session)
    assert found is not None
    assert found.id == test_user.id

    # Login inexistant
    not_found = check_login("unknown_login", db_session)
    assert not_found is None


def test_create_access_token():
    token = create_access_token(data={"sub": "42", "role": "student"})
    assert isinstance(token, str)
    assert len(token) > 20


# ==========================================
# 2. Tests de l'inscription étudiant (register_student)
# ==========================================

def test_register_student_success(client, db_session):
    payload = {
        "first_name": "Jean",
        "last_name": "Dupont",
        "login_stud": "jdupont",
        "email": "jdupont@student.42.fr",
        "password": "Password123!",
        "level": 4.5,
        "campus": "Paris",
        "phone": "0601020304",
        "bio": "Passionné par le web et l'IA",
    }

    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 201
    data = response.json()
    # Le token n'est plus retourné dans le corps JSON (retrait localStorage)
    assert "access_token" not in data
    assert "token_type" not in data
    assert data["role"] == "student"
    assert data["login"] == "jdupont"
    assert isinstance(data["user_id"], int)

    # Le token est transmis via cookie HttpOnly
    assert "access_token" in response.cookies
    token = response.cookies["access_token"]
    assert token is not None

    # Vérification du token JWT
    payload_jwt = jwt.decode(
        token, settings.secret_key, algorithms=[settings.algorithm]
    )
    assert payload_jwt.get("sub") == str(data["user_id"])
    assert payload_jwt.get("role") == "student"

    # Vérification en base de données
    user = db_session.execute(
        select(User).where(User.login == "jdupont")
    ).scalar_one_or_none()
    assert user is not None
    assert user.email == "jdupont@student.42.fr"
    assert user.role == "student"
    assert user.is_a2f_enabled is False
    assert password_hash.verify("Password123!", user.password_hash)

    # Vérification du profil étudiant
    assert user.student_profile is not None
    assert user.student_profile.first_name == "Jean"
    assert user.student_profile.last_name == "Dupont"
    assert float(user.student_profile.level) == 4.5
    assert user.student_profile.campus == "Paris"


def test_register_student_invalid_password(client):
    payload = {
        "first_name": "Jean",
        "last_name": "Dupont",
        "login_stud": "jdupont2",
        "email": "jdupont2@student.42.fr",
        "password": "simple",  # Invalide
        "level": 2.0,
        "campus": "Paris",
    }
    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid password"


def test_register_student_minimal_payload_logs_in(client, db_session):
    """Self-registration from the frontend form: no level/phone/bio."""
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "login_stud": "alovelace",
        "email": "ada@example.com",
        "password": "Password123!",
        "campus": "Paris",
    }
    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 201
    assert "access_token" in response.cookies

    user = db_session.execute(
        select(User).where(User.login == "alovelace")
    ).scalar_one()
    assert user.student_profile.level == 0

    # The cookie set on register authenticates the following requests
    profile = client.get("/api/profile")
    assert profile.status_code == 200
    assert profile.json()["login"] == "alovelace"


def test_register_student_empty_campus(client):
    payload = {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "login_stud": "alovelace2",
        "email": "ada2@example.com",
        "password": "Password123!",
        "campus": "",
    }
    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 422


def test_register_student_duplicate_email(client, test_user):
    payload = {
        "first_name": "Autre",
        "last_name": "Nom",
        "login_stud": "unique_login",
        "email": test_user.email,  # Déjà pris
        "password": "Password123!",
        "level": 1.0,
        "campus": "Nice",
    }
    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already used"


def test_register_student_duplicate_login(client, test_user):
    payload = {
        "first_name": "Autre",
        "last_name": "Nom",
        "login_stud": test_user.login,  # Déjà pris
        "email": "unique_email@test.com",
        "password": "Password123!",
        "level": 1.0,
        "campus": "Nice",
    }
    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Login already used"


def test_register_student_invalid_email_format(client):
    payload = {
        "first_name": "Jean",
        "last_name": "Dupont",
        "login_stud": "jdupont_bad",
        "email": "not-an-email",
        "password": "Password123!",
        "level": 2.0,
        "campus": "Paris",
    }
    response = client.post("/api/auth/register/student", json=payload)
    assert response.status_code == 422


# ==========================================
# 3. Tests de l'inscription staff (register_staff)
# ==========================================

def test_register_staff_success(client, db_session):
    payload = {
        "email": "staff@42.fr",
        "password": "StaffPassword123!",
        "login_staff": "staff_member",
    }
    response = client.post("/api/auth/register/staff", json=payload)
    assert response.status_code == 201
    data = response.json()
    # Le token n'est plus retourné dans le corps JSON (retrait localStorage)
    assert "access_token" not in data
    assert "token_type" not in data
    assert data["role"] == "staff"
    assert data["login"] == "staff_member"
    assert isinstance(data["user_id"], int)

    # Le token est transmis via cookie HttpOnly
    assert "access_token" in response.cookies
    token = response.cookies["access_token"]
    assert token is not None

    # Vérification du token JWT
    payload_jwt = jwt.decode(
        token, settings.secret_key, algorithms=[settings.algorithm]
    )
    assert payload_jwt.get("sub") == str(data["user_id"])
    assert payload_jwt.get("role") == "staff"

    # Vérification en base
    user = db_session.execute(
        select(User).where(User.login == "staff_member")
    ).scalar_one_or_none()
    assert user is not None
    assert user.role == "staff"
    assert user.email == "staff@42.fr"


def test_register_staff_invalid_password(client):
    payload = {
        "email": "staff2@42.fr",
        "password": "weak",
        "login_staff": "staff2",
    }
    response = client.post("/api/auth/register/staff", json=payload)
    assert response.status_code == 400
    assert "invalid password" in response.json()["detail"].lower()


def test_register_staff_duplicate_email(client, test_user):
    payload = {
        "email": test_user.email,
        "password": "StaffPassword123!",
        "login_staff": "new_staff_login",
    }
    response = client.post("/api/auth/register/staff", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already used"


def test_register_staff_duplicate_login(client, test_user):
    payload = {
        "email": "unique_staff@42.fr",
        "password": "StaffPassword123!",
        "login_staff": test_user.login,
    }
    response = client.post("/api/auth/register/staff", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Login already used"


# ==========================================
# 4. Tests de connexion classique (/login)
# ==========================================

def test_login_success_with_login(client, test_user):
    # Form data OAuth2PasswordRequestForm
    response = client.post(
        "/api/auth/login",
        data={"username": test_user.login, "password": "AncienMotDePasse123!"},
    )
    assert response.status_code == 200
    data = response.json()
    # Le token n'est plus retourné dans le corps JSON (retrait localStorage)
    assert "access_token" not in data
    assert "token_type" not in data
    assert data["require_2fa"] is False
    assert data["login"] == test_user.login
    assert data["user_id"] == test_user.id
    assert data["role"] == test_user.role

    # Le token est stocké dans le cookie access_token
    assert "access_token" in response.cookies
    token = response.cookies["access_token"]
    assert token is not None

    payload_jwt = jwt.decode(
        token, settings.secret_key, algorithms=[settings.algorithm]
    )
    assert payload_jwt.get("sub") == str(test_user.id)


def test_login_success_with_email(client, test_user):
    # Connexion avec l'email au lieu du login
    response = client.post(
        "/api/auth/login",
        data={"username": test_user.email, "password": "AncienMotDePasse123!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" not in data
    assert "token_type" not in data
    assert data["require_2fa"] is False
    assert data["login"] == test_user.login
    assert "access_token" in response.cookies


def test_login_invalid_password(client, test_user):
    response = client.post(
        "/api/auth/login",
        data={"username": test_user.login, "password": "WrongPassword456!"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect login or password"


def test_login_unknown_user(client):
    response = client.post(
        "/api/auth/login",
        data={"username": "unknown_user", "password": "AnyPassword123!"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect login or password"


# ==========================================
# 5. Tests OAuth 42 (/42/login)
# ==========================================

@pytest.mark.anyio
async def test_login_with_42_success(client, db_session):
    # Mock des réponses httpx vers l'API 42 (Response.json() est synchrone dans httpx)
    from unittest.mock import MagicMock
    mock_token_response = MagicMock()
    mock_token_response.status_code = 200
    mock_token_response.json.return_value = {"access_token": "fake_42_oauth_token"}

    mock_user_response = MagicMock()
    mock_user_response.status_code = 200
    mock_user_response.json.return_value = {
        "email": "student42@student.42.fr",
        "login": "stud42",
        "kind": "student",
        "first_name": "Etudiant",
        "last_name": "QuaranteDeux",
        "cursus_users": [
            {"cursus_id": 21, "level": 5.42, "cursus": {"slug": "42cursus"}}
        ],
        "campus": [{"name": "Paris"}],
    }

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock, return_value=mock_token_response), \
         patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_user_response):

        response = client.post("/api/auth/42/login", json={"code": "valid_42_code"})
        assert response.status_code == 200
        data = response.json()
        assert "access_token" not in data
        assert "token_type" not in data
        assert data["login"] == "stud42"
        assert data["role"] == "student"
        assert isinstance(data["user_id"], int)

        assert "access_token" in response.cookies
        token = response.cookies["access_token"]
        assert token is not None

        # Vérification en base
        user = db_session.execute(
            select(User).where(User.email == "student42@student.42.fr")
        ).scalar_one_or_none()
        assert user is not None
        assert user.login == "stud42"
        assert user.student_profile is not None
        assert float(user.student_profile.level) == 5.42


@pytest.mark.anyio
async def test_login_with_42_invalid_token_code(client):
    from unittest.mock import MagicMock
    mock_token_response = MagicMock()
    mock_token_response.status_code = 400
    mock_token_response.json.return_value = {"error": "invalid_grant"}

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock, return_value=mock_token_response):
        response = client.post("/api/auth/42/login", json={"code": "bad_code"})
        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid or expired token"


@pytest.mark.anyio
async def test_login_with_42_api_gateway_error(client):
    from unittest.mock import MagicMock
    mock_token_response = MagicMock()
    mock_token_response.status_code = 200
    mock_token_response.json.return_value = {"access_token": "fake_token"}

    mock_user_response = MagicMock()
    mock_user_response.status_code = 502

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock, return_value=mock_token_response), \
         patch("httpx.AsyncClient.get", new_callable=AsyncMock, return_value=mock_user_response):

        response = client.post("/api/auth/42/login", json={"code": "some_code"})
        assert response.status_code == 502
        assert response.json()["detail"] == "Cannot join 42 api for getting the profile"


# ==========================================
# 6. Tests de protection des routes par Cookie (get_current_user)
# ==========================================

def test_get_profile_authenticated_with_cookie(client, test_user, auth_cookies):
    client.cookies.set("access_token", auth_cookies["access_token"])
    response = client.get("/api/profile")
    assert response.status_code == 200
    data = response.json()
    assert data["login"] == test_user.login
    assert data["email"] == test_user.email


def test_get_profile_unauthenticated(client):
    # Aucune authentification (aucun cookie envoyé)
    client.cookies.clear()
    response = client.get("/api/profile")
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"


def test_get_profile_with_invalid_cookie(client):
    client.cookies.set("access_token", "invalid_token_value")
    response = client.get("/api/profile")
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"


def test_get_profile_with_2fa_pending_cookie_rejected(client, test_user):
    # Un token avec le scope '2fa_pending' ne doit pas permettre d'accéder aux routes protégées
    token = create_access_token(
        data={"sub": str(test_user.id), "scope": "2fa_pending"}
    )
    client.cookies.set("access_token", token)
    response = client.get("/api/profile")
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
