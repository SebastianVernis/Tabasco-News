#!/usr/bin/env bash
# Publica la capa de diseño de los 75 sitios en Cloudflare Pages.
# Debe correrse desde la raíz del repo. Requiere sesión de wrangler válida
# (~/.config/.wrangler). Nunca imprime credenciales.
#
#   ./scripts/diseno/deploy_diseno.sh                # todos
#   ./scripts/diseno/deploy_diseno.sh aldiaistmo ... # sólo esos
#   PAR=4 ./scripts/diseno/deploy_diseno.sh           # 4 en paralelo
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1
ROOT=$(pwd)
PAR=${PAR:-3}
TS=$(date +%Y%m%d-%H%M)
LOG="$ROOT/reportes/diseno/deploy-$TS.log"
mkdir -p "$ROOT/reportes/diseno"

mapa="$ROOT/reportes/diseno/_sitios.txt"
python3 - "$mapa" "$@" <<'PY'
import csv, sys
mapa, pedidos = sys.argv[1], set(sys.argv[2:])
filas = list(csv.DictReader(open('sitios-oaxaca.csv', encoding='utf-8-sig')))
with open(mapa, 'w') as f:
    for r in filas:
        if pedidos and r['Slug'] not in pedidos:
            continue
        f.write(f"{r['CMS']} {r['Slug']}\n")
PY

total=$(wc -l < "$mapa")
echo "sitios: $total | paralelo: $PAR | log: ${LOG#$ROOT/}"

uno() {
  local cms=$1 slug=$2 intento ok=0
  for intento in 1 2 3; do
    if ( cd "$ROOT/oaxaca-cms-$cms/sites/$slug" 2>/dev/null && \
         WRANGLER_SEND_METRICS=false npx --yes wrangler@4 pages deploy . \
           --project-name "$slug" --branch main --commit-dirty=true \
           >> "$LOG" 2>&1 ); then
      ok=1; break
    fi
    sleep $((intento * 8))
  done
  if [ $ok -eq 1 ]; then echo "OK   $slug"; else echo "FALLA $slug" >&2; fi
}
export -f uno
export ROOT LOG

xargs -P "$PAR" -n 2 bash -c 'uno "$0" "$1"' < "$mapa" | tee "$ROOT/reportes/diseno/deploy-$TS.resumen"

ok=$(grep -c '^OK' "$ROOT/reportes/diseno/deploy-$TS.resumen" || true)
echo "publicados: ${ok:-0}/$total"
[ "${ok:-0}" -eq "$total" ]
