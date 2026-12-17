#!/usr/bin/env python3
"""
Sincroniza los correos de contacto de las paginas legales con el dominio
canonico de cada sitio (reportes/diseno/identidades.json).

El correo NUNCA se hardcodea: es contacto@<dominio canonico del sitio>.
Cuando cambie el dominio (workers.dev -> dominio propio), regenera
identidades.json (scripts/diseno/tokens.py) y corre este script.

Uso: python3 scripts/utilities/update_legal_emails.py [--dry-run]
"""

import argparse
import json
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parents[1]          # tabasco-cms/
REPO = ROOT_DIR.parent                    # Tabasco-News/
SITES_DIR = ROOT_DIR / 'sites'
IDENTIDADES = REPO / 'reportes' / 'diseno' / 'identidades.json'

LEGAL_FILES = ['privacidad.html', 'terminos.html', 'contacto.html', 'acerca-de.html']
EMAIL = re.compile(r'[\w.+-]+@[\w.-]+\.\w{2,}')
# Placeholders de formulario que NO se sustituyen (no son correos del sitio).
PLACEHOLDERS = {'tu@correo.mx', 'tu@correo.com', 'contacto@ejemplo.mx'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    ids = json.loads(IDENTIDADES.read_text(encoding='utf-8'))
    total = 0
    for t in ids:
        dominio = t['dominio'].removeprefix('www.')
        contacto = t['contacto']
        assert contacto == 'contacto@' + dominio, (
            f"{t['slug']}: contacto ({contacto}) no deriva de {dominio}")
        sitio = SITES_DIR / t['slug']
        if not sitio.is_dir():
            print(f'[SKIP] {t["slug"]}: sin directorio')
            continue
        cambios = []
        for nombre in LEGAL_FILES:
            f = sitio / nombre
            if not f.exists():
                continue
            contenido = f.read_text(encoding='utf-8')
            nuevo = EMAIL.sub(
                lambda m: m.group(0) if m.group(0) in PLACEHOLDERS else contacto,
                contenido)
            if nuevo != contenido:
                cambios.append(nombre)
                if not a.dry_run:
                    f.write_text(nuevo, encoding='utf-8')
        if cambios:
            total += len(cambios)
            print(f'  {t["slug"]:<26} {contacto}  ->  {" ".join(cambios)}')
    print(f'\n{"DRY-RUN: " if a.dry_run else ""}{total} archivos tocados')


if __name__ == '__main__':
    main()
