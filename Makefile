COMPOSE = podman compose -f docker-compose.yml --env-file .env

all: secrets
	$(COMPOSE) up --build -d

secrets:
	sh nginx/tools/secrets.sh

down:
	$(COMPOSE) down

fclean:
	$(COMPOSE) down --volumes --remove-orphans

re: down all

reset: fclean all

.PHONY: all secrets down fclean re reset
