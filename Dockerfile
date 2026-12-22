ARG NGINX_VERSION=1.27.5
FROM nginxinc/nginx-unprivileged:${NGINX_VERSION}-alpine

ARG GIT_SHA=dev
LABEL org.opencontainers.image.title="Pofaki Font Showcase & Download Site" \
      org.opencontainers.image.source="https://github.com/amiralibg/pofaki-font" \
      org.opencontainers.image.licenses="OFL-1.1" \
      org.opencontainers.image.revision="${GIT_SHA}"

COPY --chown=101:101 deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 web/ /usr/share/nginx/html/
COPY --chown=101:101 dist/fonts/ /usr/share/nginx/html/fonts/
COPY --chown=101:101 dist/pofaki-font-v2.0.zip /usr/share/nginx/html/downloads/pofaki-font-v2.0.zip
COPY --chown=101:101 assets/ /usr/share/nginx/html/assets/

USER 101
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["wget", "-qO-", "http://127.0.0.1:8080/healthz"]

ENTRYPOINT ["nginx", "-g", "daemon off;"]
