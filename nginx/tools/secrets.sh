#!/bin/sh
set -eu

. "$(pwd)/.env"

mkdir -p ./secrets

if [ ! -f "./secrets/tls.key" ] || [ ! -f "./secrets/tls.crt" ]; then
    openssl req -x509 -nodes \
        -out ./secrets/tls.crt -keyout ./secrets/tls.key \
        -subj "/C=FR/ST=IDF/L=Paris/O=42/OU=42/CN=${DOMAIN_NAME}/UID=${USER}" \
        -addext "subjectAltName=DNS:${DOMAIN_NAME}"

    chmod 644 ./secrets/tls.crt
    chmod 600 ./secrets/tls.key
fi

# JWT signing key
if [ -z "${SECRET_KEY:-}" ]; then
    new_key=$(openssl rand -hex 32)
    if grep -q '^SECRET_KEY=' .env; then
        sed -i "s/^SECRET_KEY=.*/SECRET_KEY=${new_key}/" .env
    else
        printf '\nSECRET_KEY=%s\n' "$new_key" >> .env
    fi
    printf 'SECRET_KEY généré dans .env\n'
fi

missing=0

for secret in tls.key tls.crt postgres_password.txt vault_admin.txt smtp.env init_role_id.txt; do
    if [ ! -s "secrets/$secret" ]; then
        printf 'Secret manquant : secrets/%s\n' "$secret" >&2
        missing=1
    fi
done

if [ ! -f "secrets/vault_token.txt" ]; then
    printf 'Secret manquant : secrets/%s\n' "$secret" >&2
    missing=1
fi


if [ "$missing" -ne 0 ]; then
    exit 1
fi

printf 'Tous les secrets sont présents.\n'
