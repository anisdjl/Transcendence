FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_PYTHON_DOWNLOADS=0 \
    UV_NO_DEV=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

WORKDIR /app

# 1. On ne copie QUE les fichiers de lock/config
COPY pyproject.toml uv.lock README.md ./

# 2. On installe UNIQUEMENT les dépendances tierces (mis en cache)
RUN uv sync --locked --no-install-project

# 3. On copie le code source seulement maintenant
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic

# 4. On installe le projet s'il le faut (quasi instantané)
RUN uv sync --locked --no-editable

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"]
