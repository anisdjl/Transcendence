FROM docker.io/hashicorp/vault:1.20

USER root
RUN apk add --no-cache curl
COPY vault.sh /vault.sh
RUN chmod +x /vault.sh
USER vault
ENTRYPOINT ["/vault.sh"]
