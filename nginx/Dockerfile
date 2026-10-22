FROM ghcr.io/coreruleset/coraza-crs:nginx
USER root
RUN chown -R nginx:nginx /tmp/coraza /var/log/coraza
COPY conf/nginx.conf /templates/nginx.conf
COPY conf/waf-rule.conf /opt/coraza/rules.d/waf-rule.conf