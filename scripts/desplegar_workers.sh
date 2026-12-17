#!/usr/bin/env bash
# Despliega los 50 sitios como Workers con assets, 4 en paralelo.
# Un renglón por sitio en reportes/despliegue-workers.log.
set -uo pipefail
RAIZ=/home/sebastianvernis/projects/Tabasco-News
SITES="$RAIZ/tabasco-cms/sites"
LOG="$RAIZ/reportes/despliegue-workers.log"
W="${WRANGLER_BIN:-$(command -v wrangler || ls -d ~/.npm/_npx/*/node_modules/.bin/wrangler | head -1)}"
: > "$LOG"
uno() {
  local s="$1"
  if (cd "$SITES/$s" && "$W" deploy >/tmp/wrangler-$s.log 2>&1); then
    echo "OK $s"
  else
    echo "FAIL $s"
  fi
}
export -f uno
export SITES LOG W
ls -1 "$SITES" | xargs -P4 -I{} bash -c 'uno "$@"' _ {} | tee -a "$LOG"
echo "--- ok=$(grep -c '^OK' "$LOG") fail=$(grep -c '^FAIL' "$LOG")"
