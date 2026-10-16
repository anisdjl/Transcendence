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
echo -n "$DB_USER" > /app/secrets/postgres_user.txt
echo -n "$DB_PASSWORD" > /app/secrets/postgres_password.txt

echo "[DEBUG] Lancement ..."
exec "$@"
