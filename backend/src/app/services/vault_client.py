import httpx
from fastapi import HTTPException
from pydantic import BaseModel

VAULT_ADDR = "https://vault:8200"
VAULT_CRT = "/vault/certs/vault.crt"
VAULT_TOKEN_PATH = "/shared/vault_token"
SECRET_PATH = "/v1/secret/data/transcendance/backend"


class VaultSmtpSecrets(BaseModel):
    smtp_user: str
    smtp_password: str
    uid_api_42: str
    secrets_key_42: str
    admin_password: str


class VaultDbSecrets(BaseModel):
    username: str
    password: str


def get_token() -> str:
    try:
        with open(VAULT_TOKEN_PATH, "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Token Vault manquant")


def get_vault_db_secrets() -> VaultDbSecrets:
    token = get_token()
    try:
        with httpx.Client(verify=VAULT_CRT) as client:
            response = client.get(
                f"{VAULT_ADDR}/v1/database/creds/fastapi-role",
                headers={"X-Vault-Token": token},
                timeout=6.0,
            )
            response.raise_for_status()
            data = response.json()["data"]
            return VaultDbSecrets(**data)
    except httpx.HTTPError as e:
        print(f"Erreur, raison : {e}")
        raise HTTPException(status_code=500, detail="Erreur identifiant")


def get_vault_secrets_sync() -> VaultSmtpSecrets:
    token = get_token()
    try:
        with httpx.Client(verify=VAULT_CRT) as client:
            response = client.get(
                f"{VAULT_ADDR}{SECRET_PATH}",
                headers={"X-Vault-Token": token},
                timeout=6.0,
            )
            response.raise_for_status()  # si erreur -> leve
            data = response.json()["data"]["data"]
            return VaultSmtpSecrets(**data)
    except httpx.HTTPError as e:
        print(f"Erreur, raison : {e}")
        raise HTTPException(status_code=500, detail="Erreur identifiant")


async def get_vault_secrets_async() -> VaultSmtpSecrets:
    token = get_token()
    try:
        async with httpx.AsyncClient(verify=VAULT_CRT) as client:
            response = await client.get(
                f"{VAULT_ADDR}{SECRET_PATH}",
                headers={"X-Vault-Token": token},
                timeout=6.0,
            )
            response.raise_for_status()
            data = response.json()["data"]["data"]
            return VaultSmtpSecrets(**data)
    except httpx.HTTPError as e:
        print(f"Erreur, raison : {e}")
        raise HTTPException(status_code=500, detail="Erreur identifiant")
