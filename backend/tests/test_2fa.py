from datetime import UTC, datetime, timedelta
import jwt
import pyotp
import pytest
from app.models import User
from app.routers.auth import create_access_token
from app.settings import settings


# ==========================================
# 1. Tests de la configuration 2FA (/2fa/setup)
# ==========================================

def test_2fa_setup_unauthenticated(client):
    client.cookies.clear()
    response = client.post("/api/auth/2fa/setup")
    assert response.status_code == 401


def test_2fa_setup_success(client, test_user, auth_cookies, db_session):
    client.cookies.set("access_token", auth_cookies["access_token"])
    response = client.post("/api/auth/2fa/setup")
    assert response.status_code == 200
    data = response.json()

    assert "secret" in data
    assert "qr_code" in data
    assert data["qr_code"].startswith("data:image/png;base64,")
    assert len(data["secret"]) >= 16

    # Vérification en base de données
    db_session.refresh(test_user)
    assert test_user.a2f == data["secret"]
    assert test_user.is_a2f_enabled is False


def test_2fa_setup_already_enabled_rejected(client, test_user_2fa):
    user, _ = test_user_2fa
    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    client.cookies.set("access_token", token)

    response = client.post("/api/auth/2fa/setup")
    assert response.status_code == 400
    assert response.json()["detail"] == "2fa is already activated on this device"


# ==========================================
# 2. Tests de l'activation 2FA (/2fa/enable)
# ==========================================

def test_2fa_enable_unauthenticated(client):
    client.cookies.clear()
    response = client.post("/api/auth/2fa/enable", json={"code": "123456"})
    assert response.status_code == 401


def test_2fa_enable_no_pending_configuration(client, test_user, auth_cookies):
    # test_user n'a pas appelé /2fa/setup (a2f is None)
    client.cookies.set("access_token", auth_cookies["access_token"])
    response = client.post(
        "/api/auth/2fa/enable",
        json={"code": "123456"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "No pending 2fa configuration"


def test_2fa_enable_invalid_code(client, test_user, auth_cookies, db_session):
    # Configuration préalable du secret TOTP
    secret = pyotp.random_base32()
    test_user.a2f = secret
    db_session.commit()

    client.cookies.set("access_token", auth_cookies["access_token"])
    response = client.post(
        "/api/auth/2fa/enable",
        json={"code": "000000"},  # Code erroné
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired token"


def test_2fa_enable_success(client, test_user, auth_cookies, db_session):
    # Configuration préalable du secret TOTP
    secret = pyotp.random_base32()
    test_user.a2f = secret
    db_session.commit()

    # Génération du code TOTP valide à l'instant T
    valid_code = pyotp.TOTP(secret).now()

    client.cookies.set("access_token", auth_cookies["access_token"])
    response = client.post(
        "/api/auth/2fa/enable",
        json={"code": valid_code},
    )
    assert response.status_code == 200
    assert response.json()["message"] == "2fa enabled successfully"

    # Vérification en base de données
    db_session.refresh(test_user)
    assert test_user.is_a2f_enabled is True


def test_2fa_enable_already_enabled_rejected(client, test_user_2fa):
    user, secret = test_user_2fa
    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    client.cookies.set("access_token", token)

    valid_code = pyotp.TOTP(secret).now()
    response = client.post(
        "/api/auth/2fa/enable",
        json={"code": valid_code},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "2fa is already enabled"


# ==========================================
# 3. Tests de connexion avec 2FA activée (/login)
# ==========================================

def test_login_requires_2fa_when_enabled(client, test_user_2fa):
    user, _ = test_user_2fa
    client.cookies.clear()
    response = client.post(
        "/api/auth/login",
        data={"username": user.login, "password": "Password2FA123!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data.get("require_2fa") is True
    # Le tmp_token n'est plus dans le corps JSON (retrait localStorage)
    assert "tmp_token" not in data

    # Le token temporaire est stocké dans le cookie HttpOnly 'temp_auth_token'
    assert "temp_auth_token" in response.cookies
    tmp_token = response.cookies["temp_auth_token"]

    # Vérification du token temporaire (doit avoir le scope 2fa_pending)
    payload = jwt.decode(
        tmp_token, settings.secret_key, algorithms=[settings.algorithm]
    )
    assert payload.get("scope") == "2fa_pending"
    assert payload.get("sub") == str(user.id)


# ==========================================
# 4. Tests de vérification du code 2FA (/login/verify-2fa-code)
# ==========================================

def test_verify_2fa_login_success(client, test_user_2fa):
    user, secret = test_user_2fa
    tmp_token = create_access_token(
        data={"sub": str(user.id), "scope": "2fa_pending"},
        expires_delta=timedelta(minutes=5),
    )
    valid_code = pyotp.TOTP(secret).now()

    client.cookies.set("temp_auth_token", tmp_token)
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": valid_code},
    )
    assert response.status_code == 200
    data = response.json()
    # Le token n'est plus retourné dans le corps JSON
    assert "access_token" not in data
    assert "token_type" not in data
    assert data["require_2fa"] is False
    assert data["login"] == user.login
    assert data["user_id"] == user.id
    assert data["role"] == user.role

    # Le token final d'accès est reçu par cookie HttpOnly
    assert "access_token" in response.cookies
    final_token = response.cookies["access_token"]
    assert final_token is not None

    # Vérification que le cookie de session donne accès au profil
    profile_res = client.get("/api/profile")
    assert profile_res.status_code == 200
    assert profile_res.json()["login"] == user.login


def test_verify_2fa_login_missing_token(client):
    client.cookies.clear()
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": "123456"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Expired token"


def test_verify_2fa_login_invalid_code(client, test_user_2fa):
    user, _ = test_user_2fa
    tmp_token = create_access_token(
        data={"sub": str(user.id), "scope": "2fa_pending"},
        expires_delta=timedelta(minutes=5),
    )

    client.cookies.set("temp_auth_token", tmp_token)
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": "000000"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "2fa code is invalid"


def test_verify_2fa_login_expired_token(client, test_user_2fa):
    user, secret = test_user_2fa
    # Token expiré (dans le passé)
    expired_token = create_access_token(
        data={"sub": str(user.id), "scope": "2fa_pending"},
        expires_delta=timedelta(minutes=-1),
    )
    code = pyotp.TOTP(secret).now()

    client.cookies.set("temp_auth_token", expired_token)
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": code},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Token expired"


def test_verify_2fa_login_invalid_scope(client, test_user_2fa):
    user, secret = test_user_2fa
    # Token standard sans le scope '2fa_pending'
    normal_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    code = pyotp.TOTP(secret).now()

    client.cookies.set("temp_auth_token", normal_token)
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": code},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid token"


def test_verify_2fa_login_malformed_token(client):
    client.cookies.set("temp_auth_token", "invalid.jwt.token")
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": "123456"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


def test_verify_2fa_login_invalid_code_length(client):
    client.cookies.set("temp_auth_token", "any_token")
    # Longueur != 6 (validation Pydantic)
    response = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": "123"},
    )
    assert response.status_code == 422


# ==========================================
# 5. Test du cycle complet de bout en bout (E2E)
# ==========================================

def test_full_2fa_lifecycle(client):
    # 1. Inscription d'un nouvel étudiant
    register_payload = {
        "first_name": "Bob",
        "last_name": "Dylan",
        "login_stud": "bdylan",
        "email": "bdylan@student.42.fr",
        "password": "SecurePassword123!",
        "level": 3.0,
        "campus": "Paris",
    }
    reg_res = client.post("/api/auth/register/student", json=register_payload)
    assert reg_res.status_code == 201
    assert "access_token" in reg_res.cookies
    assert "access_token" not in reg_res.json()

    # 2. Première connexion -> pas de 2FA requise
    login_res = client.post(
        "/api/auth/login",
        data={"username": "bdylan", "password": "SecurePassword123!"},
    )
    assert login_res.status_code == 200
    login_data = login_res.json()
    assert "access_token" not in login_data
    assert login_data.get("require_2fa") is False
    assert "access_token" in login_res.cookies

    # 3. Setup de la 2FA -> obtention du QR code et du secret
    setup_res = client.post("/api/auth/2fa/setup")
    assert setup_res.status_code == 200
    secret = setup_res.json()["secret"]

    # 4. Activation de la 2FA avec le code TOTP
    code = pyotp.TOTP(secret).now()
    enable_res = client.post(
        "/api/auth/2fa/enable",
        json={"code": code},
    )
    assert enable_res.status_code == 200

    # 5. Deuxième connexion -> 2FA maintenant requise
    # On vide les cookies pour tester comme un client qui se reconnecte
    client.cookies.clear()
    login_2fa_res = client.post(
        "/api/auth/login",
        data={"username": "bdylan", "password": "SecurePassword123!"},
    )
    assert login_2fa_res.status_code == 200
    login_2fa_data = login_2fa_res.json()
    assert login_2fa_data.get("require_2fa") is True
    assert "tmp_token" not in login_2fa_data
    assert "temp_auth_token" in login_2fa_res.cookies

    # 6. Validation du code 2FA (le cookie temp_auth_token est envoyé automatiquement par le client)
    code_2fa = pyotp.TOTP(secret).now()
    verify_res = client.post(
        "/api/auth/login/verify-2fa-code",
        json={"code": code_2fa},
    )
    assert verify_res.status_code == 200
    verify_data = verify_res.json()
    assert "access_token" not in verify_data
    assert "access_token" in verify_res.cookies

    # 7. Accès réussi au profil avec le cookie final access_token
    profile_res = client.get("/api/profile")
    assert profile_res.status_code == 200
    assert profile_res.json()["login"] == "bdylan"
