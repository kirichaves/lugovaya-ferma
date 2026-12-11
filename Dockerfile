FROM php:8.4-cli
WORKDIR /app
COPY public/ public/
COPY src/ src/
COPY tools/sitemap.php tools/sitemap.php
COPY router.php render-start.sh render-init.php render-router.php ./
RUN mkdir -p /app/var && chown -R www-data:www-data /app/var /app/public && chmod 700 /app/var && chmod +x /app/render-start.sh
USER www-data
ENV FERMA_DEMO=0 PORT=10000 FERMA_DATA_DIR=/app/var
EXPOSE 10000
CMD ["sh", "/app/render-start.sh"]
