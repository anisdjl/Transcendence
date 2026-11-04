#!/bin/bash
set -e

echo "[DEBUG] En attente de l'agent..."
until [ -f /shared/vault_token ]; do
    sleep 1
done
echo "[DEBUG] Sortie boucle"

exec "$@"
