FROM alpine:3.23.5

RUN apk add --no-cache nginx

COPY conf/nginx.conf /etc/nginx/nginx.conf

EXPOSE 443
CMD ["nginx", "-g", "daemon off;"]
