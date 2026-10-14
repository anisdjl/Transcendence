FROM docker.io/hashicorp/vault:latest
USER root
RUN apk add --no-cache postgresql-client

COPY claim_token.sh /claim_token.sh
COPY vault.sh /vault.sh

RUN chmod +x /claim_token.sh /claim_token.sh
USER vault
ENTRYPOINT ["/claim_token.sh"]
