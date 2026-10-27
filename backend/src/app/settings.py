from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    email_from: str
    frontend_url: str
    postgres_user: str = "transcendance"
    postgres_password: str
    postgres_db: str
    postgres_port: str
    uid_api_42: str
    secrets_key_42: str

    model_config = SettingsConfigDict(extra="ignore", secrets_dir="/run/secrets")


settings = Settings()
