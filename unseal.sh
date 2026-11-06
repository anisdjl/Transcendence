#!/bin/sh
set -eu

# Les cles restent dans des fichiers locaux prives, ignores par Git.
umask 077
OUTPUT="secrets/vault-init.txt"
KEYS_FILE="pass.txt"
TOKEN_SECRET_FILE="secrets/vault_token.txt"

vault_command() {
    podman compose exec -T \
        -e VAULT_ADDR=https://127.0.0.1:8200 \
        -e VAULT_SKIP_VERIFY=true \
        vault vault "$@"
}

# Vault renvoie 0 s'il est ouvert, 2 s'il est verrouille.
attempt=0
status_code=1
while [ "$attempt" -lt 30 ]; do
    status_code=0
    status=$(vault_command status -format=json 2>/dev/null) || status_code=$?
    if [ "$status_code" -eq 0 ] || [ "$status_code" -eq 2 ]; then
        break
    fi
    attempt=$((attempt + 1))
    sleep 1
done

if [ "$status_code" -ne 0 ] && [ "$status_code" -ne 2 ]; then
    echo "Vault ne repond pas apres 30 tentatives." >&2
    exit 1
fi

# Recuperer aussi les cles laissees par une ancienne execution interrompue.
if [ ! -s "$OUTPUT" ] && [ -s vault_output.txt ]; then
    mv vault_output.txt "$OUTPUT"
fi

if printf '%s' "$status" | grep -q '"initialized":[[:space:]]*false'; then
    if [ -s "$OUTPUT" ] || [ -s "$KEYS_FILE" ]; then
        echo "Des anciennes cles existent : verifier le volume Vault avant de continuer." >&2
        exit 1
    fi
    vault_command operator init -key-shares=5 -key-threshold=3 > "$OUTPUT"
fi

if [ ! -s "$KEYS_FILE" ]; then
    if [ ! -s "$OUTPUT" ]; then
        echo "Vault est initialise, mais ses cles sont introuvables." >&2
        exit 1
    fi
    # awk est disponible sur macOS et Linux, contrairement a grep -P.
    awk '
        /^Unseal Key [0-9]+:/ { print $4 }
        /^Initial Root Token:/ { print $4 }
    ' "$OUTPUT" > "$KEYS_FILE"
fi

if [ "$(wc -l < "$KEYS_FILE" | tr -d ' ')" -ne 6 ]; then
    echo "pass.txt doit contenir cinq cles puis le jeton initial." >&2
    exit 1
fi
chmod 600 "$KEYS_FILE"
if [ -f "$OUTPUT" ]; then chmod 600 "$OUTPUT"; fi

head -n 3 "$KEYS_FILE" | while IFS= read -r key; do
    vault_command operator unseal "$key" </dev/null >/dev/null
done

tail -n 1 "$KEYS_FILE" > "$TOKEN_SECRET_FILE"
# Le conteneur vault-init doit pouvoir lire ce fichier monte en lecture seule.
chmod 644 "$TOKEN_SECRET_FILE"
echo "Vault deverrouille. Cles conservees localement."
