from unittest.mock import patch
from app.models import User
from app.routers.auth import password_hash
from app.routers.password import create_reset_token


# 1. Test de la demande d'email (avec mock SMTP)
@patch("app.routers.password.send_email_password_reset")
def test_forgot_password_sends_email(mock_send_email, client, test_user):
  response = client.post(
      "/api/profile/forget-password", json={"email": test_user.email}
  )

  assert response.status_code == 200
  assert mock_send_email.called
  # On vérifie que l'email ciblé est bien le bon
  assert mock_send_email.call_args[0][0] == test_user.email


# 2. Test du reset réussi
def test_reset_password_success(client, db_session, test_user):
  token = create_reset_token(test_user)

  response = client.post(
      "/api/profile/reset-password",
      json={"token": token, "new_password": "NouveauMotDePasse456!"},
  )

  assert response.status_code == 200

  # Vérification en base que le hash a bien changé
  db_session.refresh(test_user)
  assert password_hash.verify("NouveauMotDePasse456!", test_user.password_hash)


# 3. Test de réutilisation du même token (doit échouer)
def test_reset_password_cannot_reuse_token(client, test_user):
  token = create_reset_token(test_user)

  # Premier passage -> succès
  client.post(
      "/api/profile/reset-password",
      json={"token": token, "new_password": "NouveauMotDePasse456!"},
  )

  # Deuxième passage avec le même token -> rejeté 400
  response2 = client.post(
      "/api/profile/reset-password",
      json={"token": token, "new_password": "AutreMotDePasse789!"},
  )

  assert response2.status_code == 400
  assert response2.json()["detail"] == "Invalid or expired token"


# 4. Test refus de mettre le même mot de passe
def test_reset_password_same_password_rejected(client, test_user):
  token = create_reset_token(test_user)

  response = client.post(
      "/api/profile/reset-password",
      json={"token": token, "new_password": "AncienMotDePasse123!"},
  )

  assert response.status_code == 400
