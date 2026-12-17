#!/usr/bin/env python3
"""Control de calidad del sistema editorial antes de desplegar.

Comprueba, sitio por sitio, que el render dejó todo lo que necesita la capa
nueva y que no rompió la estructura de Fase 1 (functions/, robots, _routes).
Escribe reportes/diseno/qa.json y resume en consola.

Uso: python3 scripts/diseno/qa_diseno.py [--site slug]
"""
import argparse
import json
import re
from pathlib import Path

BASE = Path('/mnt/disco2/projects/Oaxaca-News')
ARQ = BASE / 'scripts' / 'diseno' / 'arquetipos'
API = 'https://oaxaca-cms-{cms}.oaxaca.workers.dev'


def balance(css):
    return css.count('{') - css.count('}')


def revisar(t):
    d = BASE / f"oaxaca-cms-{t['cms']}" / 'sites' / t['slug']
    fallos, avisos = [], []
    idx = d / 'index.html'
    if not idx.exists():
        return {'slug': t['slug'], 'fallos': ['sin index.html'], 'avisos': []}
    html = idx.read_text(encoding='utf-8')
    css = (d / 'tema.css').read_text(encoding='utf-8') if (d / 'tema.css').exists() else ''
    if not css:
        fallos.append('sin tema.css')
    elif balance(css):
        fallos.append(f'tema.css desbalanceado ({balance(css):+d})')
    if API.format(cms=t['cms']) not in html:
        fallos.append('data-api no coincide con el CMS')
    if f'data-site="{t["slug"]}"' not in html:
        fallos.append('falta data-site')
    slots = len(re.findall(r'data-slot="', html))
    if slots < 3:
        fallos.append(f'sólo {slots} slots')
    for pieza in ('app.js', 'articulo.js', 'articulo/index.html', 'seccion/index.html'):
        if not (d / pieza).exists():
            fallos.append(f'falta {pieza}')
    if html.count('<h1') != 1:
        avisos.append(f'{html.count("<h1")} h1 en portada')
    if 'undefined' in html:
        fallos.append('literal undefined en portada')
    if not re.search(r'<link rel="canonical"', html):
        fallos.append('sin canonical')
    if 'style.css' in html or 'components.js' in html:
        fallos.append('quedó el marco viejo en portada')
    for pieza in ('_routes.json', 'robots.txt'):
        if not (d / pieza).exists():
            fallos.append(f'falta {pieza}')
    if not (d / 'functions').is_dir():
        fallos.append('sin functions/')
    arq = t['arquetipo']
    for ext in ('.py', '.css'):
        if not (ARQ / f'{arq}{ext}').exists():
            fallos.append(f'falta arquetipo {arq}{ext}')
    art = d / 'articulo' / 'index.html'
    if art.exists():
        a = art.read_text(encoding='utf-8')
        if 'articulo.js' not in a:
            fallos.append('nota sin articulo.js')
        if 'style.css' in a or 'components.js' in a:
            fallos.append('nota con marco viejo')
    sec = d / 'seccion' / 'index.html'
    if sec.exists():
        s = sec.read_text(encoding='utf-8')
        if 'data-vista="seccion"' not in s:
            fallos.append('sección sin data-vista')
        if 'sec-grid' not in s:
            fallos.append('sección sin rejilla')
    fijas = [p for p in ('acerca-de.html', 'contacto.html', 'privacidad.html', 'terminos.html') if (d / p).exists()]
    for p in fijas:
        txt = (d / p).read_text(encoding='utf-8')
        if 'components.js' in txt or 'style.css' in txt:
            avisos.append(f'{p} conserva el marco viejo')
    return {'slug': t['slug'], 'arquetipo': t['arquetipo'], 'slots': slots,
            'fallos': fallos, 'avisos': avisos}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site')
    a = ap.parse_args()
    ids = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
    if a.site:
        ids = [i for i in ids if i['slug'] == a.site]
    filas = [revisar(t) for t in ids]
    ok = [f for f in filas if not f['fallos']]
    for f in filas:
        if f['fallos']:
            print(f"✗ {f['slug']:<26} {', '.join(f['fallos'][:3])}")
    print(f"\nOK {len(ok)}/{len(filas)}")
    avisos = [a for f in filas for a in f['avisos']]
    for a in avisos[:10]:
        print('· ' + a)
    salida = BASE / 'reportes' / 'diseno' / 'qa.json'
    salida.write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'reporte: {salida.relative_to(BASE)}')


if __name__ == '__main__':
    main()
