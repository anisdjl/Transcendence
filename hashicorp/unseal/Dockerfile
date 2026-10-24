FROM docker.io/hashicorp/vault:1.20

USER root
RUN apk add --no-cache curl

COPY init.sh /init.sh
RUN chmod +x /init.sh

USER vault
ENTRYPOINT ["/init.sh"]
