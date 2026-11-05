#!/bin/sh
set -e

if [ ! -f "/run/secrets/vault_token" ]; then
    echo "Vault token file doesn't find"
    exit 1
fi
V_ROOT_TOKEN=$(cat /run/secrets/vault_token)

export HOME=/tmp

exec vault server -dev -dev-listen-address="0.0.0.0:8200" -dev-root-token-id="${V_ROOT_TOKEN}"
