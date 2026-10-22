_This project has been created as part of the 42 curriculum by adjelili, arouland, eprieur, hbrunet and ymoumene._

# 42 Job Board

## Description

## Instructions

### Set-Up

```shell
cp .env.example .env \
&& mkdir -p secrets \
&& openssl rand -hex 32 > secrets/postgres_password.txt \
&& chmod 644 secrets/postgres_password.txt \
&& openssl rand -hex 32 > secrets/vault_token.txt \
&& chmod 644 secrets/vault_token.txt
```

## Resources
