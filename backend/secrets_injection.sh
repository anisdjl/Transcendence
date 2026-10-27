#!/bin/bash
# set -eux # [Pour du Debug]
set -e

echo "[DEBUG] Secret script"
until [ -f /shared/secret_id ]; do
    echo "[DEBUG] En attente du chemin"
    sleep 1
done

ROLE_ID=$(cat /shared/role_id)
SECRET_ID=$(cat /shared/secret_id)

# Conncexion AppRole
VAULT_LOGIN=$(curl -s --request POST \
  --data '{"role_id": "'"$ROLE_ID"'", "secret_id": "'"$SECRET_ID"'"}' \
  http://vault:8200/v1/auth/approle/login)

TEMP_TOKEN=$(echo "$VAULT_LOGIN" | jq -r '.auth.client_token')

if [ "$TEMP_TOKEN" = "null" ] || [ -z "$TEMP_TOKEN" ]; then
    echo "[ERREUR] Authentification AppRole échouée."
    exit 1
fi

#rm -f /shared/role_id /shared/secret_id
VAULT_RESPONSE=$(curl -s -H "X-Vault-Token: ${TEMP_TOKEN}" http://vault:8200/v1/database/creds/fastapi-role)

#extraction
DB_USER=$(echo "$VAULT_RESPONSE" | jq -r '.data.username')
DB_PASSWORD=$(echo "$VAULT_RESPONSE" | jq -r '.data.password')

if [ "$DB_USER" = "null" ] || [ -z "$DB_USER" ]; then
    echo "[DEBUG] Introuvable."
    exit 1
fi

export POSTGRES_USER=$DB_USER
export POSTGRES_PASSWORD=$DB_PASSWORD

echo "[DEBUG] Script lancé"
exec "$@"
