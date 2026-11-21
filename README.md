_This project has been created as part of the 42 curriculum by adjelili, arouland, eprieur, hbrunet and ymoumene._

# 42 Job Board

## Description

## Instructions

### Set-Up

```shell
`cp .env.example .env \
&& mkdir -p secrets \
&& cp smtp.env.example secrets/smtp.env \
&& chmod 644 secrets/smtp.env \
&& openssl rand -hex 32 > secrets/postgres_password.txt \
&& chmod 644 secrets/postgres_password.txt \
&& openssl rand -hex 32 > secrets/vault_token.txt \
&& chmod 644 secrets/vault_token.txt \
&& openssl rand -hex 32 > secrets/vault_admin.txt \
&& chmod 644 secrets/vault_admin.txt \
&& openssl rand -hex 32 > secrets/init_role_id.txt \
&& chmod 644 secrets/init_role_id.txt`
```

Penser a remplacer les variables dans .env et secrets/smtp.env qui sont sur XXX.

To put the db password already in the volume:

```shell
podman compose up -d postgresql
podman compose exec postgresql sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "ALTER USER CURRENT_USER PASSWORD '\''$(cat /run/secrets/postgres_password)'\''"'
make
```

502 Bad Gateway problem, restart containers (nginx IP issue):

```shell
make re
```

When podman is not running:

```shell
systemctl --user start podman.socket
```

## Resources
