# COMPOSE = podman compose -f docker-compose.yml --env-file .env

COMPOSE := podman compose

# To run with the db migration
RUN_BACKEND := $(COMPOSE) run --rm backend

# To run without the db (tests and lint)
RUN_BACKEND_NODEPS := $(COMPOSE) run --rm --no-deps backend

all: up

up: secrets
	@./unseal.sh &
	$(COMPOSE) up --build -d
	@$(COMPOSE) exec vault sh -c 'VAULT_ADDR="http://127.0.0.1:8200" VAULT_TOKEN=$$(cat /run/secrets/vault_token) vault read database/creds/fastapi-role'

secrets:
	sh nginx/tools/secrets.sh

down:
	$(COMPOSE) down

build:
	$(COMPOSE) build

logs:
	$(COMPOSE) logs -f

adminer:
	@podman compose exec vault sh -c 'VAULT_ADDR="http://127.0.0.1:8200" vault login -method=userpass username=elf404 > /dev/null && VAULT_ADDR="http://127.0.0.1:8200" vault read database/creds/fastapi-role'

# Check lint
lint:
	$(RUN_BACKEND_NODEPS) ruff check .
	$(RUN_BACKEND_NODEPS) ruff format --check .
	$(RUN_BACKEND_NODEPS) mypy .

format:
	$(RUN_BACKEND_NODEPS) ruff format .
	$(RUN_BACKEND_NODEPS) ruff check --fix .

test:
	cd backend && uv run pytest -v

test-auth:
	cd backend && uv run pytest -v tests/test_auth.py tests/test_2fa.py

# Delete Python caches
clean:
	find backend -type d \( -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache -o -name .mypy_cache \) -prune -exec rm -rf {} +

# Warning: delete the volumes
fclean: clean
	$(COMPOSE) down --volumes --remove-orphans
	@rm pass.txt

re: down all

# Warning: delete the volumes
reset: fclean all

.PHONY: all up secrets down build logs lint format clean fclean re reset test test-auth test-cov up down build logs
