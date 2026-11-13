#!/bin/sh
set -e

echo " [DEBUG] Start"

export VAULT_ADDR='https://vault:8200'
export VAULT_CACERT='/vault/certs/vault.crt'

mkdir -p /shared

echo "[DEBUG] Vérification du fichier de token Vault..."
if [ -d /vault/certs/vault_token.txt ]; then
    echo "[ERROR] /vault/certs/vault_token.txt est un dossier au lieu d'un fichier" >&2
    rm -rf /vault/certs/vault_token.txt
fi

if [ ! -f /vault/certs/vault_token.txt ]; then
    touch /vault/certs/vault_token.txt
fi

if [ ! -f /shared/vault_token ] && [ -f /vault/certs/vault_token.txt ]; then
    cp /vault/certs/vault_token.txt /shared/vault_token
fi

sleep 8
echo "[DEBUG] Attente du déverrouillage manuel de Vault..."
until curl -sk --cacert $VAULT_CACERT $VAULT_ADDR/v1/sys/health | grep -q '"sealed":false'; do
    sleep 3
done

DB_ROOT_PASSWORD=$(cat /run/secrets/postgres_password)

echo "[DEBUG] Attente d'unseal.sh..."
until [ -f /vault/certs/vault_token.txt ] && [ -s /vault/certs/vault_token.txt ]; do
    sleep 1
done
export VAULT_TOKEN=$(tr -d '\n\r ' < /vault/certs/vault_token.txt)

if [ ! -f /shared/vault_token ] || [ ! -s /shared/vault_token ]; then
    cp /vault/certs/vault_token.txt /shared/vault_token
fi

# Check
if ! vault secrets list | grep -q "^database/"; then
  vault secrets enable database || true

  vault write database/config/my-postgresql-database \
      plugin_name=postgresql-database-plugin \
      allowed_roles="fastapi-role" \
      connection_url="postgresql://{{username}}:{{password}}@postgresql:5432/${POSTGRES_DB}?sslmode=disable" \
      username="${POSTGRES_USER}" \
      password="${DB_ROOT_PASSWORD}"

    vault write database/roles/fastapi-role \
      db_name=my-postgresql-database \
      creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}' SUPERUSER; GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO \"{{name}}\"; GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO \"{{name}}\";" \
      revocation_statements="REASSIGN OWNED BY \"{{name}}\" TO \"${POSTGRES_USER}\"; DROP OWNED BY \"{{name}}\"; DROP ROLE \"{{name}}\";" \
      default_ttl="4h" \
      max_ttl="380h"

  vault write -f database/rotate-root/my-postgresql-database
else
  echo "[DEBUG] Deja active"
fi

echo "[DEBUG] Politique de role"

vault policy write fastapi-policy - <<EOF
path "database/creds/fastapi-role" {
  capabilities = ["read"]
}
EOF

# Connexion via acc
vault auth enable approle || true

vault write auth/approle/role/backend-role token_policies="fastapi-policy" \
    token_ttl=1h token_max_ttl=1h

vault write -f -format=json auth/approle/role/backend-role/secret-id secret_id_num_uses=1 | grep -o '"secret_id": *"[^"]*"' | head -n 1 | cut -d'"' -f4 > /shared/backend_secret_id

echo "[DEBUG] Recup"
vault write auth/approle/role/backend-role/role-id role_id="$(cat /run/secrets/init_role_id)"

echo "[DEBUG] Creation du compte"

# Gestion de la politique admin
vault policy write fastapi-policy - <<EOF
path "database/creds/fastapi-role" {
  capabilities = ["read"]
}
path "secret/data/transcendance/backend" {
  capabilities = ["read"]
}
EOF

vault policy write admin-policy - <<EOF
path "*" {
  capabilities = ["create", "read", "update", "delete", "list", "sudo"]
}
EOF

# Active l'auth par mot de passe
vault auth enable userpass || true

# Creation du compte
vault write auth/userpass/users/elf404 \
    password="$(cat /run/secrets/vault_admin)" \
    policies="admin-policy"

vault secrets enable -path=secret kv-v2 || true

if vault kv get secret/transcendance/backend > /dev/null 2>&1; then
    echo "[DEBUG] smtp.env deja init"
else
    echo "[DEBUG] smtp.env initialisation"
    if [ -f "/tmp/smtp.env" ]; then
        source /tmp/smtp.env
        vault kv put secret/transcendance/backend \
            smtp_user="$SMTP_USER" \
            smtp_password="$SMTP_PASSWORD" \
            uid_api_42="$UID_API_42" \
            secrets_key_42="$SECRETS_KEY_42" \
            admin_password="$(cat /run/secrets/vault_admin)"

        echo "[DEBUG] Envoie reussis"
    else
        echo "[DEBUG] Le fichier smtp.env introuvable"
    fi
fi

echo "[DEBUG] Vault pret"