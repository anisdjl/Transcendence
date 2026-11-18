import time

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker

from app.services.vault_client import get_vault_db_secrets
from app.settings import settings

creds = None
creds_expiry = 0
time_seconds = 10800


def get_db_creds(force_restart: bool = True):
    global creds, creds_expiry
    if force_restart or creds is None or time.time() >= creds_expiry:
        creds = get_vault_db_secrets()
        creds_expiry = time.time() + time_seconds
    return creds


vault_secrets_db = get_db_creds()
DATABASE_URL = f"postgresql+psycopg://{vault_secrets_db.username}:\
{vault_secrets_db.password}@postgresql:{settings.postgres_port}/{settings.postgres_db}"

engine = create_engine(
    f"postgresql+psycopg://@postgresql:{settings.postgres_port}/{settings.postgres_db}",
    pool_recycle=time_seconds,
    pool_pre_ping=True,
)


# receive_do_connect(dialect, conn_rec, cargs, cparams)
@event.listens_for(engine, "do_connect")
def vault_connection(dialect, conn_rec, cargs, cparams):
    creds = get_db_creds()
    cparams["user"] = creds.username
    cparams["password"] = creds.password


@event.listens_for(engine, "handle_error")
def handle_revoked(exception):
    err = exception.original_exception
    if err and (
        "permission denied" in str(err) or "InsufficientPrivilege" in type(err).__name__
    ):
        get_db_creds(force_restart=True)
        exception.invalidate_pool_on_disconnect = True
        exception.is_disconnect = True


# Activate pgvector extension
with engine.connect() as conn:
    conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    conn.commit()

session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# ? : Base = declarative_base()


def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()
