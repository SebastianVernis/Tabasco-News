#!/usr/bin/env python3
"""Humo de la capa de diseño en producción: portada, sección y nota por sitio."""
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path('/mnt/disco2/projects/Oaxaca-News')
API = 'https://oaxaca-cms-{cms}.oaxaca.workers.dev'
UA = {'user-agent': 'Mozilla/5.0 (smoke diseno)'}


def trae(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode('utf-8', 'replace')


def primero(slug, cms):
    try:
        _, txt = trae(f'{API.format(cms=cms)}/api/articles?site={slug}&limit=1')
        arts = json.loads(txt).get('articles') or []
        return arts[0]['slug'] if arts else None
    except Exception:
        return None


def revisar(t):
    slug, cms = t['slug'], t['cms']
    dominio = t.get('dominio') or slug + '.pages.dev'
    base = 'https://' + dominio
    fallos = []
    try:
        est, html = trae(base + '/')
        if est != 200:
            fallos.append(f'portada {est}')
        if not re.search(r'/tema\.css\?v=', html):
            fallos.append('portada sin tema.css versionado')
        if 'data-slot' not in html:
            fallos.append('portada sin slots')
        est, css = trae(base + '/tema.css')
        if est != 200 or len(css) < 4000:
            fallos.append(f'tema.css {est} {len(css)}b')
        est, js = trae(base + '/app.js')
        if est != 200 or len(js) < 4000 or 'portada' not in js:
            fallos.append(f'app.js {est} {len(js)}b')
        est, sec = trae(base + '/seccion/')
        if est != 200 or 'sec-grid' not in sec:
            fallos.append(f'seccion {est}')
        art = primero(slug, cms)
        if art:
            est, nota = trae(f'{base}/articulo/{art}')
            if est != 200:
                fallos.append(f'nota {est}')
            elif 'art-cuerpo' not in nota:
                fallos.append('nota sin esqueleto')
    except Exception as e:
        fallos.append(type(e).__name__ + ': ' + str(e)[:60])
    return {'slug': slug, 'ok': not fallos, 'fallos': fallos}


def main():
    ids = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
    with ThreadPoolExecutor(max_workers=8) as ex:
        filas = list(ex.map(revisar, ids))
    malos = [f for f in filas if not f['ok']]
    for f in malos:
        print('✗', f['slug'], '|', '; '.join(f['fallos'][:3]))
    print(f"OK {len(filas) - len(malos)}/{len(filas)}")
    (BASE / 'reportes' / 'smoke-diseno.json').write_text(
        json.dumps(filas, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
