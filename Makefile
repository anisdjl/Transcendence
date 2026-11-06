# COMPOSE = podman compose -f docker-compose.yml --env-file .env

COMPOSE := podman compose

# To run with the db migration
RUN_BACKEND := $(COMPOSE) run --rm backend

# To run without the db (tests and lint)
RUN_BACKEND_NODEPS := $(COMPOSE) run --rm --no-deps backend

TEST_DB := transcendance_test_db

all: up

up: secrets
	$(COMPOSE) stop backend vault-renew
	$(COMPOSE) up --build -d postgresql vault vault-renew
	sh ./unseal.sh
	$(COMPOSE) up --build --no-deps --force-recreate --exit-code-from vault-init vault-init
	$(COMPOSE) up --build -d --force-recreate backend frontend nginx adminer squid

secrets:
	@mkdir -p secrets
	sh hashicorp/tls_cert.sh
	sh nginx/tools/secrets.sh

down:
	$(COMPOSE) down

build:
	$(COMPOSE) build

logs:
	$(COMPOSE) logs -f

adminer:
	@podman compose exec vault sh -c 'VAULT_ADDR="https://127.0.0.1:8200" VAULT_SKIP_VERIFY=true vault login -method=userpass username=elf404 > /dev/null && VAULT_ADDR="https://127.0.0.1:8200" VAULT_SKIP_VERIFY=true vault read database/creds/fastapi-role'

# Check lint
lint:
	$(RUN_BACKEND_NODEPS) ruff check .
	$(RUN_BACKEND_NODEPS) ruff format --check .
	$(RUN_BACKEND_NODEPS) mypy .

format:
	$(RUN_BACKEND_NODEPS) ruff format .
	$(RUN_BACKEND_NODEPS) ruff check --fix .

# Disposable postgres for the tests: in memory, deleted when stopped
test-db:
	@podman container exists $(TEST_DB) || podman run -d --rm --name $(TEST_DB) \
		--tmpfs /var/lib/postgresql/data:rw,mode=0777 \
		-e POSTGRES_USER=test -e POSTGRES_PASSWORD=test -e POSTGRES_DB=transcendance_test \
		-p 127.0.0.1:55432:5432 docker.io/pgvector/pgvector:pg17 \
		postgres -c timezone=Europe/Paris
	@until podman exec $(TEST_DB) pg_isready -q -h 127.0.0.1 -U test -d transcendance_test; do sleep 1; done

test-db-down:
	-podman stop $(TEST_DB)

test: test-db
	cd backend && uv run pytest -v

test-cov: test-db
	cd backend && uv run pytest --cov --cov-report=term-missing

test-auth: test-db
	cd backend && uv run pytest -v tests/test_auth.py tests/test_2fa.py

# Delete Python caches
clean:
	find backend -type d \( -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache -o -name .mypy_cache \) -prune -exec rm -rf {} +

# Warning: delete the volumes
fclean: clean
	$(COMPOSE) down --volumes --remove-orphans

re: down all

# Warning: delete the volumes
reset: fclean all

.PHONY: all up secrets down build logs lint format clean fclean re reset test test-db test-db-down test-auth test-cov up down build logs
