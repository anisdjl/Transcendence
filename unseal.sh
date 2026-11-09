#!/bin/sh
set -e

export VAULT_SKIP_VERIFY=true

until podman ps --format "{{.Names}}" | grep "vault" | grep -v "init" | grep -q "."; do
  sleep 1
done

VAULT_CONTAINER=$(podman ps --format "{{.Names}}" | grep "vault" | grep -v "init" | head -n 1)
VAULT="podman exec -e VAULT_SKIP_VERIFY=true $VAULT_CONTAINER vault"

until $VAULT status -address=https://127.0.0.1:8200 >/dev/null 2>&1 || [ $? -eq 2 ]; do
  sleep 1
done

OUTPUT="vault_output.txt"
KEYS_FILE="./secrets/pass.txt"
TOKEN_SECRET_FILE="./secrets/vault_token.txt"

# Init
if curl -sk https://127.0.0.1:8200/v1/sys/health | grep -q '"initialized":false'; then
    echo " [DEBUG] Unseal"
    echo " [DEBUG] Init clé"
    $VAULT operator init -address=https://127.0.0.1:8200 > "$OUTPUT" || true
    > "$KEYS_FILE"

    # Extraire les mdp :
    awk '/^Unseal Key [0-9]+:/ { print $4 }' "$OUTPUT" | sort -u >> "$KEYS_FILE"
    awk '/^Initial Root Token:/ { print $4 }' "$OUTPUT" | sort -u >> "$KEYS_FILE"
fi

if [ ! -f "$KEYS_FILE" ]; then
    echo "pass.txt manquant"
    exit 1
fi

echo "[DEBUG] Mise a jour token"
tail -n 1 "$KEYS_FILE" | tr -d '\n\r ' > "$TOKEN_SECRET_FILE"

# Entré les mdp :
n=1
while IFS= read -u 3 -r key; do
    clean_key=$(echo "$key" | tr -d '\n\r ')

    if [ "$n" -le 3 ] && [ -n "$clean_key" ]; then
        $VAULT operator unseal -address=https://127.0.0.1:8200 "$clean_key" > /dev/null
    fi
    n=$((n + 1))
done 3< "$KEYS_FILE"

if [ -e "$OUTPUT" ]; then
    rm "$OUTPUT"
fi
