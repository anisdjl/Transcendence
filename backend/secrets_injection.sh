#!/bin/bash
set -e

# until [ -f /shared/vault_token ]; do
#     sleep 1
# done

echo "[DEBUG] En attente ..."
while true; do
    if [ -s "/shared/vault_token" ]; then
        TOKEN=$(cat /shared/vault_token)
        STATUS=$(curl -k -s -o /dev/null -w "%{http_code}" \
            -H "X-Vault-Token: $TOKEN" https://vault:8200/v1/database/creds/fastapi-role)
        if [ "$STATUS" = "200" ]; then
            break
        fi
    fi
    sleep 1
done

echo "[DEBUG] Vault est prêt, lancement d'Alembic..."

echo "[DEBUG] Sortie boucle"

exec "$@"
