#!/bin/sh
set -eu

. "$(pwd)/.env"

if [ ! -f "./secrets/vault.key" ] || [ ! -f "./secrets/vault.crt" ]; then
    openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
      -keyout ./secrets/vault.key -out ./secrets/vault.crt \
      -subj "/CN=vault" \
      -addext "subjectAltName = DNS:vault,DNS:localhost,IP:127.0.0.1"

    chmod 644 ./secrets/vault.crt
    chmod 644 ./secrets/vault.key
fi

missing=0

for secret in vault.key vault.crt; do
    if [ ! -s "secrets/$secret" ]; then
        printf 'Secret manquant : secrets/%s\n' "$secret" >&2
        missing=1
    fi
done

if [ "$missing" -ne 0 ]; then
    exit 1
fi

printf 'Certificat tls vault present.\n'
