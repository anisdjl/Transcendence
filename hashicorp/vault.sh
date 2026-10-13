#!/bin/sh
set -e

echo " [DEBUG] Start"
sleep 8

export VAULT_ADDR='http://vault:8200'

DB_ROOT_PASSWORD=$(cat /run/secrets/postgres_password)
export VAULT_TOKEN=$(cat /run/secrets/vault_token)
vault secrets enable database || true

vault write database/config/my-postgresql-database \
    plugin_name=postgresql-database-plugin \
    allowed_roles="fastapi-role" \
    connection_url="postgresql://{{username}}:{{password}}@postgresql:5432/${POSTGRES_DB}?sslmode=disable" \
    username="${POSTGRES_USER}" \
    password="${DB_ROOT_PASSWORD}"

vault write database/roles/fastapi-role \
    db_name=my-postgresql-database \
    creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; \
                         GRANT ALL PRIVILEGES ON DATABASE \"${POSTGRES_DB}\" TO \"{{name}}\";" \
    default_ttl="720h" max_ttl="8760h"

vault write -f database/rotate-root/my-postgresql-database

echo "[DEBUG] Vault pret, normalement, si sa fonctionne, sa devrait, ou pas"
