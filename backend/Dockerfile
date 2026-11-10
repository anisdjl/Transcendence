FROM python:3.13-slim
ARG INSTALL_DEV=0

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_PYTHON_DOWNLOADS=0 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src
RUN apt-get update && apt-get install -y curl jq && rm -rf /var/lib/apt/lists/*
WORKDIR /app

# 1. On ne copie QUE les fichiers de lock/config
COPY pyproject.toml uv.lock README.md ./

# 2. On installe UNIQUEMENT les dépendances tierces (mis en cache)
RUN if [ "$INSTALL_DEV" = "1" ]; then uv sync --locked --no-install-project; \
	else uv sync --locked --no-install-project --no-dev; fi

# 3. On copie le code source seulement maintenant
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic

COPY secrets_injection.sh /secrets_injection.sh
RUN chmod +x /secrets_injection.sh

# 4. On installe le projet s'il le faut (quasi instantané)
RUN uv sync --locked --no-editable
ENTRYPOINT ["/secrets_injection.sh"]
RUN if [ "$INSTALL_DEV" = "1" ]; then uv sync --locked --no-editable; \
    else uv sync --locked --no-editable --no-dev; fi

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --ws-max-size 4096"]
