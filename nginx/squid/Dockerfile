FROM alpine:3.23.5

RUN apk add --no-cache squid

COPY conf/squid.conf /etc/squid/

RUN mkdir -p /var/log/squid \
    && chown -R squid:squid /var/log/squid && chmod +x /etc/squid/squid.conf

USER squid

RUN squid -k parse #verify configuration is correct

EXPOSE 3128

CMD ["squid", "-N"]