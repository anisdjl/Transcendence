import httpx
from fastapi import HTTPException
from pydantic import BaseModel

VAULT_ADDR = "https://vault:8200"
VAULT_CRT = "/vault/certs/vault.crt"
VAULT_TOKEN_PATH = "/shared/vault_token"
SECRET_PATH = "/v1/secret/data/transcendance/backend"

class VaultSecrets(BaseModel):
    smtp_user: str
    smtp_password: str
    uid_api_42: str
    secrets_key_42: str

def get_token() -> str:
    try:
        with open(VAULT_TOKEN_PATH, "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Token Vault manquant")

def get_vault_secrets_sync() -> VaultSecrets:
    token = get_token()
    try:
        with httpx.Client(verify=VAULT_CRT) as client:
            response = client.get(f"{VAULT_ADDR}{SECRET_PATH}", headers={"X-Vault-Token": token}
                    , timeout=6.0)
            response.raise_for_status() # si erreur -> leve
            data = response.json()["data"]["data"]
            return VaultSecrets(**data)
    except httpx.HTTPError as e:
            print(f"Erreur, raison : {e}")
            raise HTTPException(status_code=500, detail="Erreur identifiant")

async def get_vault_secrets_async() -> VaultSecrets:
    token = get_token()
    try:
        with httpx.AsyncClient(verify=VAULT_CRT) as client:
            response = await client.get(f"{VAULT_ADDR}{SECRET_PATH}", headers={"X-Vault-Token": token}
                    , timeout=6.0)
            response.raise_for_status()
            data = response.json()["data"]["data"]
            return VaultSecrets(**data)
    except httpx.HTTPError as e:
            print(f"Erreur, raison : {e}")
            raise HTTPException(status_code=500, detail="Erreur identifiant")
