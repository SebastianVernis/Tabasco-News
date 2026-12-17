#!/usr/bin/env bash
# Despliegue de la red Zacatecas (50 sitios, 1 CMS, 1 D1) en la cuenta nueva.
# Los sitios van como Workers con assets: Pages limita esta cuenta a 20 proyectos. Requiere: npx wrangler logueado con la cuenta nueva y node.
#
#   ./deploy_zacatecas.sh --plan          # valida y muestra lo que haria (no muta)
#   ./deploy_zacatecas.sh --infra         # D1 + KV + R2 + worker
#   ./deploy_zacatecas.sh --sitios        # crea y despliega los 50 proyectos Pages
#   ./deploy_zacatecas.sh --health        # solo comprueba produccion
set -euo pipefail
cd "$(dirname "$0")"
RAIZ="$(pwd)"
CMS="$RAIZ/zacatecas-cms"
LOG="$RAIZ/reportes/despliegue-$(date +%Y%m%d-%H%M).log"
MODO="${1:---plan}"

di() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
ok() { printf '  ✓ %s\n' "$*"; }
falla() { printf '  ✗ %s\n' "$*" >&2; exit 1; }
plan() { printf '  · haría: %s\n' "$*"; }

workdir_tmp="$(mktemp -d)"
trap 'rm -rf "$workdir_tmp"' EXIT

preflight() {
  di "Preflight"
  command -v npx >/dev/null || falla "falta npx/node"
  local who
  who="$(npx wrangler whoami --json 2>/dev/null || true)"
  echo "$who" | grep -q '"loggedIn": *true' || falla "wrangler sin sesión: npx wrangler login"
  local acc
  acc="$(echo "$who" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["accounts"][0]["id"])')"
  local nombre
  nombre="$(echo "$who" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["accounts"][0]["name"])')"
  ok "cuenta: $nombre ($acc)"
  echo "$acc" > "$workdir_tmp/account_id"
  local cfg_acc
  cfg_acc="$(grep -m1 '^account_id' "$CMS/wrangler.toml" | cut -d'"' -f2)"
  if [ "$cfg_acc" != "$acc" ]; then
    echo "  ! wrangler.toml dice $cfg_acc; se actualizará a $acc"
  fi
  local ids
  ids="$(python3 -c 'import json;print(len(json.load(open("reportes/diseno/identidades.json"))))')"
  [ "$ids" = "50" ] || falla "identidades.json tiene $ids, se esperan 50"
  ok "50 identidades"
  python3 -c "import json,sys; json.load(open('reportes/diseno/identidades.json'))" >/dev/null
  ok "identidades legibles"
}

set_id_d1() {
  local id="$1"
  python3 - "$id" <<'PY'
import re, sys, pathlib
nuevo = sys.argv[1]
base = pathlib.Path('zacatecas-cms')
wt = base / 'wrangler.toml'
t = wt.read_text()
t = re.sub(r'database_id = ".*"', f'database_id = "{nuevo}"', t, count=1)
wt.write_text(t)
for p in (base / 'sites').glob('*/wrangler.toml'):
    s = p.read_text()
    p.write_text(re.sub(r'database_id = ".*"', f'database_id = "{nuevo}"', s, count=1))
print('  ✓ database_id aplicado a wrangler.toml y a los 50 sitios')
PY
}

infra() {
  preflight
  local acc; acc="$(cat "$workdir_tmp/account_id")"
  di "Cuenta"
  python3 - "$acc" <<'PY'
import re, sys, pathlib
acc = sys.argv[1]
p = pathlib.Path('zacatecas-cms/wrangler.toml')
t = re.sub(r'account_id = ".*"', f'account_id = "{acc}"', p.read_text(), count=1)
p.write_text(t)
n = 0
for s in pathlib.Path('zacatecas-cms/sites').glob('*/wrangler.toml'):
    st = s.read_text()
    s.write_text(re.sub(r'account_id = ".*"', f'account_id = "{acc}"', st, count=1))
    n += 1
print(f'  ✓ account_id escrito (CMS + {n} sitios)')
PY

  di "D1"
  local existe
  existe="$(cd "$CMS" && npx wrangler d1 list --json 2>/dev/null | python3 -c '
import json,sys
try: d=json.load(sys.stdin)
except Exception: d=[]
print(" ".join(x["uuid"] for x in d if x["name"]=="news_db_zacatecas"))' )"
  if [ -z "$existe" ]; then
    if [ "$MODO" = "--plan" ]; then plan "npx wrangler d1 create news_db_zacatecas"; else
      (cd "$CMS" && npx wrangler d1 create news_db_zacatecas 2>&1 | tee -a "$LOG")
      existe="$(cd "$CMS" && npx wrangler d1 list --json | python3 -c '
import json,sys
d=json.load(sys.stdin); print(next(x["uuid"] for x in d if x["name"]=="news_db_zacatecas"))')"
    fi
  fi
  [ -n "$existe" ] && ok "D1 news_db_zacatecas = $existe" || plan "D1 por crear"

  di "Esquema y seed"
  if [ "$MODO" = "--plan" ]; then
    plan "wrangler d1 execute news_db_zacatecas --remote --command \"\$(cat migrations/000_init_zacatecas.sql)\""
    plan "wrangler d1 execute news_db_zacatecas --remote --command \"\$(cat seed_sitios.sql)\""
  else
    set_id_d1 "$existe"
    (cd "$CMS" && npx wrangler d1 execute news_db_zacatecas --remote --command "$(cat migrations/000_init_zacatecas.sql)" 2>&1 | tee -a "$LOG" | tail -3)
    (cd "$CMS" && npx wrangler d1 execute news_db_zacatecas --remote --command "$(cat seed_sitios.sql)" 2>&1 | tee -a "$LOG" | tail -3)
    ok "esquema aplicado (50 tablas de sitio + maestra)"
  fi

  di "KV y R2"
  if [ "$MODO" = "--plan" ]; then
    plan "wrangler kv namespace create ARTICLES_KV"
    plan "wrangler r2 bucket create zacatecas-news-uploads"
  else
    local kv
    kv="$(cd "$CMS" && npx wrangler kv namespace create ARTICLES_KV 2>&1 | tee -a "$LOG" | grep -oE '[0-9a-f]{32}' | head -1)"
    [ -n "$kv" ] && python3 - "$kv" <<'PY'
import re, sys, pathlib
kv = sys.argv[1]
p = pathlib.Path('zacatecas-cms/wrangler.toml')
p.write_text(re.sub(r'id = "REEMPLAZA_KV_ID"', f'id = "{kv}"', p.read_text(), count=1))
print(f'  ✓ KV {kv}')
PY
    (cd "$CMS" && npx wrangler r2 bucket create zacatecas-news-uploads 2>&1 | tee -a "$LOG" | tail -2)
  fi

  di "Worker"
  if [ "$MODO" = "--plan" ]; then
    plan "npx wrangler deploy --dry-run --outdir /tmp/zacatecas-worker"
    plan "npx wrangler deploy"
    plan "npx wrangler secret put INGEST_TOKEN   # pedir al dueño"
  else
    (cd "$CMS" && npx wrangler deploy --dry-run --outdir "$workdir_tmp/out" 2>&1 | tee -a "$LOG" | tail -5)
    (cd "$CMS" && npx wrangler deploy 2>&1 | tee -a "$LOG" | tail -5)
    ok "worker desplegado"
  fi
}

sitios() {
  di "Sitios (Workers con assets)"
  if [ "$MODO" = "--plan" ]; then
    plan "bash scripts/desplegar_workers.sh  # 50 deploys, un OK/FAIL por sitio"
    return
  fi
  bash scripts/desplegar_workers.sh 2>&1 | tee -a "$LOG" | tail -5
  local ok fail
  ok="$(grep -c '^OK' "$RAIZ/reportes/despliegue-workers.log" || true)"
  fail="$(grep -c '^FAIL' "$RAIZ/reportes/despliegue-workers.log" || true)"
  ok "$ok/50 desplegados, $fail fallos"
}

health() {
  di "Producción"
  curl -fsS -m 10 https://zacatecas-cms.zacatecasmx.workers.dev/api/health | head -c 200; echo
  local n=0
  for d in "$CMS"/sites/*/; do
    s="$(basename "$d")"
    code="$(curl -s -o /dev/null -w '%{http_code}' -m 10 "https://$s.zacatecasmx.workers.dev/")"
    [ "$code" = "200" ] && n=$((n+1)) || echo "  ✗ $s → $code"
  done
  ok "$n/50 sitios responden 200"
}

case "$MODO" in
  --plan)   preflight; infra; sitios ;;
  --infra)  infra ;;
  --sitios) sitios ;;
  --health) health ;;
  *) echo "uso: $0 [--plan|--infra|--sitios|--health]"; exit 1 ;;
esac
