FROM docker.io/hashicorp/vault:1.20
USER root
RUN apk add --no-cache postgresql-client

COPY vault_server.sh /vault_server.sh
RUN chmod +x /vault_server.sh && chown vault:vault /home/vault
USER vault
ENTRYPOINT ["/vault_server.sh"]
