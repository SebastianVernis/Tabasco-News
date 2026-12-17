#!/usr/bin/env python3
"""Publica cada sitio como Worker con assets estáticos en la cuenta nueva.

Motivo: Cloudflare limita esta cuenta a 20 proyectos de Pages y la red tiene
19, así que los sitios van como Workers (`[assets] directory = "."`), que no
tienen ese tope. El handler conserva lo que aportaban las Pages Functions:
proxy /api/*, rss, sitemap y las etiquetas OG de la nota vía D1.
"""
import json
import re
import shutil
from pathlib import Path

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
CMS = BASE / 'tabasco-cms'
SITES = CMS / 'sites'
API = 'https://tabasco-cms.tabascomx.workers.dev'

# Cuenta y D1 salen del wrangler.toml del CMS: el deploy las escribe ahí
# cuando provisiona la cuenta nueva, y los sitios heredan esos valores.
_WT = (CMS / 'wrangler.toml').read_text(encoding='utf-8')
ACC = re.search(r'account_id = "([^"]+)"', _WT).group(1)
DB = re.search(r'database_id = "([^"]+)"', _WT).group(1)

WORKER = """// Sitio {slug}: assets estáticos + las funciones que antes corrían en Pages.
import {{ handleArticleRequest }} from './article-middleware.js';

const API = '{api}';

function limpio(request) {{
  const h = new Headers(request.headers);
  h.delete('host');
  h.delete('cf-connecting-ip');
  h.delete('cf-ray');
  return h;
}}

async function aCms(url, request) {{
  const r = await fetch(url, {{ method: request.method, headers: limpio(request), redirect: 'manual' }});
  const headers = new Headers(r.headers);
  headers.set('cache-control', 'public, max-age=300');
  return new Response(r.body, {{ status: r.status, headers }});
}}

export default {{
  async fetch(request, env) {{
    const url = new URL(request.url);
    const p = url.pathname;
    const slug = env.SITE_SLUG;

    if (p === '/') return env.ASSETS.fetch(request);
    if (p.startsWith('/api/')) {{
      const destino = new URL(API + p);
      destino.search = url.search;
      if (!destino.searchParams.get('site')) destino.searchParams.set('site', slug);
      return aCms(destino.toString(), request);
    }}
    if (p === '/rss.xml' || p === '/feed.xml') return aCms(`${{API}}/api/rss/${{slug}}`, request);
    if (p === '/sitemap.xml') return aCms(`${{API}}/api/sitemap/${{slug}}`, request);
    if (p.startsWith('/articulo/')) {{
      // /articulo/<slug> se convierte a /articulo/?slug=<slug> antes del
      // middleware: si no, no encuentra la nota y redirige a la portada.
      const m = p.match(/^\/articulo\/([^/]+)\/?$/);
      let req = request;
      if (m && !url.searchParams.get('slug')) {{
        const destino = new URL(url);
        destino.searchParams.set('slug', decodeURIComponent(m[1]));
        req = new Request(destino, {{ method: request.method, headers: request.headers }});
      }}
      const next = () => env.ASSETS.fetch(new Request(new URL('/articulo/', url), request));
      return handleArticleRequest({{ request: req, env, next }}, slug);
    }}
    return env.ASSETS.fetch(request);
  }},
}};
"""

WRANGLER = """name = "{slug}"
main = "_worker.js"
compatibility_date = "2024-09-23"
compatibility_flags = ["global_fetch_strictly_public"]
workers_dev = true
preview_urls = false
account_id = "{acc}"

[assets]
directory = "."
binding = "ASSETS"
run_worker_first = true
html_handling = "auto-trailing-slash"

[[d1_databases]]
binding = "DB"
database_name = "news_db_tabasco"
database_id = "{db}"

[vars]
SITE_SLUG = "{slug}"
SITE_DOMAIN = "{slug}.tabascomx.workers.dev"
CMS_API = "{api}"
"""

ASSETSIGNORE = """wrangler.toml
_worker.js
article-middleware.js
_redirects
.wrangler/
.assetsignore
functions/
*.md
"""


def main():
    ids = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
    middleware = SITES / ids[0]['slug'] / 'functions' / '_shared' / 'article-middleware.js'
    assert middleware.exists(), middleware
    for t in ids:
        d = SITES / t['slug']
        shutil.copy2(middleware, d / 'article-middleware.js')
        (d / '_worker.js').write_text(WORKER.format(slug=t['slug'], api=API), encoding='utf-8')
        (d / '.assetsignore').write_text(ASSETSIGNORE, encoding='utf-8')
        (d / 'wrangler.toml').write_text(WRANGLER.format(slug=t['slug'], acc=ACC, db=DB, api=API), encoding='utf-8')
    print(f'{len(ids)} sitios preparados como Worker con assets')


if __name__ == '__main__':
    main()
