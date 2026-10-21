#!/bin/sh
set -e

echo " [DEBUG] Start"
sleep 8

export VAULT_ADDR='http://vault:8200'

DB_ROOT_PASSWORD=$(cat /run/secrets/postgres_password)
export VAULT_TOKEN=$(cat /run/secrets/vault_token)

if vault secrets list | grep -q "^database/"; then
  echo "[DEBUG] Deja actif, exit 0 (normal)"
  exit 0
fi

vault secrets enable database || true

vault write database/config/my-postgresql-database \
    plugin_name=postgresql-database-plugin \
    allowed_roles="fastapi-role" \
    connection_url="postgresql://{{username}}:{{password}}@postgresql:5432/${POSTGRES_DB}?sslmode=disable" \
    username="${POSTGRES_USER}" \
    password="${DB_ROOT_PASSWORD}"

vault write database/roles/fastapi-role \
    db_name=my-postgresql-database \
    creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}' SUPERUSER; GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO \"{{name}}\";" \
    default_ttl="200h" \
    max_ttl="24h"

vault write -f database/rotate-root/my-postgresql-database

echo "[DEBUG] Vault pret"
