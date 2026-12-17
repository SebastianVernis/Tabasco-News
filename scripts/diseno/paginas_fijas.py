#!/usr/bin/env python3
"""Revisa las páginas fijas (acerca, contacto, privacidad, términos) con la
identidad editorial nueva. Conserva el texto y los metadatos; sustituye el
marco viejo (style.css + components.js) por la cabecera y el pie del sistema.

Uso: python3 scripts/diseno/paginas_fijas.py [--site slug] [--dry-run]
"""
import argparse
import json
import re
import sys
from pathlib import Path

BASE = Path('/mnt/disco2/projects/Tabasco-News')
sys.path.insert(0, str(BASE / 'scripts' / 'diseno'))
import base as B  # noqa: E402
from render import medir_texto, sitio_dir  # noqa: E402

PAGINAS = {
    'acerca-de.html': ('Acerca de', 'quiénes somos, nuestra misión editorial y los valores con los que cubrimos Tabasco y México.'),
    'contacto.html': ('Contacto', 'correo electrónico, redes sociales y horario de atención.'),
    'privacidad.html': ('Aviso de privacidad', 'cómo tratamos los datos personales de lectores y colaboradores.'),
    'terminos.html': ('Términos de uso', 'condiciones de uso del sitio y de sus contenidos.'),
}


def limpiar_main(html):
    """Saca el contenido útil de <main> y quita el marco viejo."""
    m = re.search(r'<main[^>]*>(.*?)</main>', html, re.S | re.I)
    if not m:
        return ''
    cuerpo = m.group(1)
    cuerpo = re.sub(r'<(script|style)[\s\S]*?</\1>', '', cuerpo, flags=re.I)
    # fuera contenedores y clases del diseño anterior
    cuerpo = re.sub(r'</?div[^>]*>', '', cuerpo, flags=re.I)
    cuerpo = re.sub(r'</?(article|section)[^>]*>', '', cuerpo, flags=re.I)
    cuerpo = re.sub(r'class="[^"]*"', '', cuerpo)
    # un solo h1: el del sistema
    cuerpo = re.sub(r'<h1[^>]*>[\s\S]*?</h1>', '', cuerpo, count=1, flags=re.I)
    cuerpo = re.sub(r'<p[^>]*class="last-updated"[^>]*>[\s\S]*?</p>', '', cuerpo, count=1, flags=re.I)
    while cuerpo.lstrip().startswith('<span') and '</span>' in cuerpo:
        fin = cuerpo.index('</span>') + len('</span>')
        cuerpo = cuerpo[fin:].lstrip()
    cuerpo = re.sub(r'\n{3,}', '\n\n', cuerpo)
    return cuerpo.strip()


def metadatos(html):
    t = re.search(r'<title>(.*?)</title>', html, re.S | re.I)
    d = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', html, re.S | re.I)
    return (t.group(1).strip() if t else ''), (d.group(1).strip() if d else '')


def construir(t, ctx, m, archivo, html):
    _, desc = metadatos(html)
    nombre, desc_def = PAGINAS[archivo]
    titulo = f'{nombre} — {t["nombre"]}'
    if not desc or desc.startswith('Noticias de la región'):
        desc = f'{nombre} de {t["nombre"]}: {desc_def}'
    cuerpo = limpiar_main(html)
    # El correo de contacto se deriva del dominio canónico del sitio: cualquier
    # dirección que traiga el cuerpo viejo se sustituye por la vigente.
    cuerpo = re.sub(r'[\w.+-]+@[\w.-]+\.\w{2,}', t['contacto'], cuerpo)
    arq = t['arquetipo']
    css_hash = f'/tema.css?v={arq}'
    head = B.head(t, ctx, titulo=titulo)
    head = head.replace('href="/tema.css"', f'href="{css_hash}"')
    return f"""{head}
<body data-medio="{t['nombre']}">
{B.cabecera(t, ctx)}
{B.navegacion(t, ctx)}
<main class="wrap fija">
  <article class="fija-prosa">
    <span class="kicker">{t['region']}</span>
    <h1>{nombre}</h1>
    {cuerpo}
  </article>
</main>
{B.pie(t, ctx)}
{B.scripts()}
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    ids = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
    if a.site:
        ids = [i for i in ids if i['slug'] == a.site]
    for t in ids:
        d = sitio_dir(t)
        m = medir_texto(t)
        ctx = {'lema': t['lema'], 'ciudad': t['ciudad'], 'firma': t['firma'],
               'secciones': t['secciones'], 'region': t['region']}
        cambios = []
        for archivo in PAGINAS:
            f = d / archivo
            if not f.exists():
                continue
            nuevo = construir(t, ctx, m, archivo, f.read_text(encoding='utf-8'))
            if f.read_text(encoding='utf-8') != nuevo:
                if not a.dry_run:
                    f.write_text(nuevo, encoding='utf-8')
                cambios.append(archivo)
        print(f"{t['slug']:<26} {' '.join(cambios) or 'sin cambios'}")


if __name__ == '__main__':
    main()
