from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    email_from: str
    frontend_url: str
    postgres_db: str
    postgres_port: str
    domain_name: str
    https_port: int

    model_config = SettingsConfigDict(extra="ignore", secrets_dir="/run/secrets")

    @property
    def allowed_origins(self) -> set[str]:
        """Origins browsers may send: the app is reached through nginx, by domain or localhost."""
        port = "" if self.https_port == 443 else f":{self.https_port}"
        return {f"https://{host}{port}" for host in (self.domain_name, "localhost")}


settings = Settings()
