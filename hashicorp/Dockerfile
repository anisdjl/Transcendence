FROM docker.io/hashicorp/vault:1.20
USER root
RUN apk add --no-cache postgresql-client

COPY claim_token.sh /claim_token.sh
RUN chmod +x /claim_token.sh && chown vault:vault /home/vault
USER vault
ENTRYPOINT ["/claim_token.sh"]
