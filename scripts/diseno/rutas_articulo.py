#!/usr/bin/env python3
"""Añade a cada sitio la reescritura /articulo/<slug> -> /articulo/?slug=<slug>.

El middleware de Functions ya resuelve el slug y reescribe los metadatos; esta
regla hace que la URL bonita sirva la página de nota (antes caía en la portada).
Idempotente: se puede correr las veces que haga falta.
"""
import csv
from pathlib import Path

BASE = Path('/mnt/disco2/projects/Oaxaca-News')
REGLA = '/articulo/:slug  /articulo/?slug=:slug  200'


def main():
    filas = list(csv.DictReader(open(BASE / 'sitios-oaxaca.csv', encoding='utf-8-sig')))
    tocados, faltan = 0, []
    for r in filas:
        d = BASE / f"oaxaca-cms-{r['CMS']}" / 'sites' / r['Slug']
        f = d / '_redirects'
        if not f.exists():
            faltan.append(r['Slug'])
            continue
        txt = f.read_text(encoding='utf-8')
        if REGLA in txt:
            continue
        lineas = txt.rstrip('\n').split('\n')
        # va antes de las reglas de /api y rss para que no la capture ninguna
        idx = next((i for i, l in enumerate(lineas) if l.startswith('/api/')), len(lineas))
        lineas[idx:idx] = ['# Nota con URL limpia', REGLA, '']
        f.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
        tocados += 1
    print(f'sitios con regla nueva: {tocados}')
    if faltan:
        print('sin _redirects:', ', '.join(faltan))


if __name__ == '__main__':
    main()
