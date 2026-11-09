FROM ghcr.io/coreruleset/coraza-crs:nginx
USER root
COPY conf/nginx.conf /templates/nginx.conf
COPY conf/waf-rule.conf /opt/coraza/config.d/waf-rule.conf
# Ownership set in a RUN layer is lost at commit under rootless podman: apply it at startup
ENTRYPOINT ["sh", "-c", "chown -R nginx:nginx /tmp/coraza /var/log/coraza && exec /entrypoint.sh \"$@\"", "--"]
CMD ["nginx", "-g", "daemon off;"]
