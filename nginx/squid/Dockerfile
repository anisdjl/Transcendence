FROM alpine:3.23.5

RUN apk add --no-cache squid

COPY conf/squid.conf /etc/squid/

USER squid

RUN squid -k parse #verify configuration is correct

EXPOSE 3128

CMD ["squid", "-N"]