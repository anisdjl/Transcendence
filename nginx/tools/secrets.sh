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

missing=0

for secret in tls.key tls.crt postgres_password.txt; do
    if [ ! -s "secrets/$secret" ]; then
        printf 'Secret manquant : secrets/%s\n' "$secret" >&2
        missing=1
    fi
done

if [ "$missing" -ne 0 ]; then
    exit 1
fi

printf 'Tous les secrets sont présents.\n'
