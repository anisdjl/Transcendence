#!/bin/bash
set -e

echo "[DEBUG] En attente de l'agent..."
until [ -f /shared/db_creds.env ]; do
    sleep 1
done
echo "[DEBUG] Sortie boucle"

source /shared/db_creds.env
exec "$@"
