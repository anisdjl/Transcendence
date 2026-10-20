#!/bin/bash
# set -eux # [Pour du Debug]
set -e

echo "[DEBUG] Injection"
V_TOKEN=$(cat /run/secrets/vault_token)

VAULT_RESPONSE=$(curl -s -H "X-Vault-Token: ${V_TOKEN}" http://vault:8200/v1/database/creds/fastapi-role)

# Extraction
DB_USER=$(echo "$VAULT_RESPONSE" | jq -r '.data.username')
DB_PASSWORD=$(echo "$VAULT_RESPONSE" | jq -r '.data.password')

if [ "$DB_USER" = "null" ] || [ -z "$DB_USER" ]; then
    echo "[DEBUG] Fail identifiant"
    echo "Réponse de Vault : $VAULT_RESPONSE"
    exit 1
fi

#injection
mkdir -p /app/secrets

export POSTGRES_USER=$DB_USER
export POSTGRES_PASSWORD=$DB_PASSWORD

echo "[DEBUG] Lancement ..."
exec "$@"
