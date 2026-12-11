#!/bin/sh
set -eu
cd "$(dirname "$0")"
export FERMA_DEMO=0
export FERMA_DATA_DIR="${FERMA_DATA_DIR:-$PWD/var}"
export FERMA_BASE_URL="${FERMA_BASE_URL:-${RENDER_EXTERNAL_URL:-}}"
if [ -n "$FERMA_BASE_URL" ]; then
  php tools/sitemap.php "$FERMA_BASE_URL"
fi
php render-init.php
exec php -S "0.0.0.0:${PORT:-10000}" -t public render-router.php
