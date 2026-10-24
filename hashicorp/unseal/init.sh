#!/bin/sh
set -e

vault server -config=/vault/config/unseal.hcl &
VAULT_PID=$!

export VAULT_ADDR='http://127.0.0.1:8200'

until curl -s $VAULT_ADDR/v1/sys/health > /dev/null; do
    sleep 1
done

# Init du premier lancement
if curl -s $VAULT_ADDR/v1/sys/health | grep -q '"initialized":false'; then
    echo "[unseal] Premiere initialisation du serrurier..."
    vault operator init -key-shares=1 -key-threshold=1 > /vault/file/init_unseal.txt

    UNSEAL_KEY=$(grep 'Unseal Key 1:' /vault/file/init_unseal.txt | awk '{print $NF}')
    ROOT_TOKEN=$(grep 'Initial Root Token:' /vault/file/init_unseal.txt | awk '{print $NF}')

    echo "$UNSEAL_KEY" > /vault/file/unseal.key
    echo "$ROOT_TOKEN" > /vault/file/root.token

    vault operator unseal "$UNSEAL_KEY" > /dev/null

    export VAULT_TOKEN="$ROOT_TOKEN"
    vault secrets enable transit
    vault write -f transit/keys/autounseal
fi

# Unlock auto à chaque redem
if curl -s $VAULT_ADDR/v1/sys/health | grep -q '"sealed":true'; then
    echo "[unseal] Deverrouillage du serrurier..."
    UNSEAL_KEY=$(cat /vault/file/unseal.key)
    vault operator unseal "$UNSEAL_KEY" > /dev/null
fi

# Génération du token
export VAULT_TOKEN=$(cat /vault/file/root.token)
TRANSIT_TOKEN=$(vault token create -orphan -policy="default" -period="24h" -field=token)
echo -n "$TRANSIT_TOKEN" > /shared/transit_token

echo "[unseal] Serrurier pret et token Transit partage dans /shared/transit_token"

wait $VAULT_PID
