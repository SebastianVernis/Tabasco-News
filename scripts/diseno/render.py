#!/usr/bin/env python3
"""Renderiza la capa de diseno de cada sitio de Tabasco: portada, nota y seccion.

Uso:
  python3 scripts/diseno/render.py --site tabascoaldia
  python3 scripts/diseno/render.py --todos
  python3 scripts/diseno/render.py --arquetipo revista
  python3 scripts/diseno/render.py --site x --dry-run

No toca functions/, robots.txt, _routes.json, favicon, logo ni las paginas
legales. Solo escribe index.html, tema.css, app.js, articulo/ y seccion/.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from html import escape as esc
from pathlib import Path

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
DIS = BASE / 'scripts' / 'diseno'
OUT = BASE / 'reportes' / 'diseno'
API = 'https://tabasco-cms.tabascomx.workers.dev'

sys.path.insert(0, str(DIS))
import base as B  # noqa: E402


def cargar_arquetipo(nombre):
    ruta = DIS / 'arquetipos' / f'{nombre}.py'
    assert ruta.exists(), f'falta el arquetipo {ruta}'
    spec = importlib.util.spec_from_file_location(f'arq_{nombre}', ruta)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def medir_texto(t):
    """Ajustes de forma derivados del sitio: evita que dos sitios compartan
    radio, filetes, caja y densidad aunque repitan paleta."""
    h = sum(ord(c) for c in t['slug'])
    forma = t.get('forma') or {}
    return {
        'radio': forma.get('radio', [0, 2, 4, 8, 12, 18][h % 6]),
        'filete': forma.get('filete', [1, 1, 2, 3][h % 4]),
        'densidad': forma.get('densidad', [0.92, 1.0, 1.06][h % 3]),
        'ratio': forma.get('ratio', ['16/9', '3/2', '4/3'][h % 3]),
        'mayus': forma.get('mayus', h % 3 == 0),
        'ancho': forma.get('ancho', [1180, 1240, 1320, 1120][h % 4]),
        'hueco': forma.get('hueco', ['clamp(1.6rem,3.4vw,3rem)', 'clamp(1.5rem,3vw,2.6rem)',
                                     'clamp(1.9rem,4vw,3.4rem)'][h % 3]),
    }


def tokens_css(t, m):
    p = t['paleta']
    f = t['fuentes']
    tam = {'fs-base': '1rem' if m['densidad'] <= 1 else '1.02rem',
           'fs-hero': m['hueco'],
           'fs-h2': 'clamp(1.25rem,2.2vw,1.75rem)',
           'fs-card': 'clamp(1.02rem,1.5vw,1.22rem)'}
    return f""":root{{
--bg:{p['bg']};--surface:{p['surface']};--ink:{p['ink']};--muted:{p['muted']};--line:{p['line']};
--accent:{p['accent']};--accent-ink:{p['accent_ink']};--band:{p['band']};
--display:'{f['display']}',Georgia,serif;--text:'{f['texto']}',system-ui,sans-serif;
--fs-base:{tam['fs-base']};--fs-hero:{tam['fs-hero']};--fs-h2:{tam['fs-h2']};--fs-card:{tam['fs-card']};
--ancho:{m['ancho']}px;--ancho-lectura:760px;--gutter:1.35rem;
--radius:{m['radio']}px;--bw:{m['filete']}px;--ratio:{m['ratio']};
--track:-.012em;--track-word:-.03em;--display-weight:700;--wordmark-size:3.6rem;
--head-rule:{m['filete']}px;--head-case:{'uppercase' if m['mayus'] else 'none'};--head-track:.01em;
--nav-gap:1.35rem;--opinion-bg:transparent;--pie-bg:transparent;
--s1:.4rem;--s2:.75rem;--s3:1.1rem;--s4:1.7rem;--s5:2.6rem;
}}
"""


def paginas(t, ctx, arq, m):
    css_arq = (DIS / 'arquetipos' / f"{t['arquetipo']}.css").read_text(encoding='utf-8')
    css_base = (DIS / 'estilos' / 'base.css').read_text(encoding='utf-8')
    css = tokens_css(t, m) + css_base + '\n' + css_arq
    if m['densidad'] != 1.0:
        css += f"\nbody{{font-size:calc(var(--fs-base)*{m['densidad']})}}\n"
    # Escritorio: el rail lateral (.art-lado, 300px) se come la columna de
    # texto dentro de un .art-shell de 720-820px y la nota queda recortada
    # (~400px). Se ensancha el shell solo donde hay dos columnas (>980px);
    # en móvil no aplica porque .art-grid pasa a 1fr.
    css += "\n@media (min-width:981px){.art-shell{max-width:1100px}}\n"
    head = B.head(t, ctx)
    cab = B.cabecera(t, ctx)
    nav = B.navegacion(t, ctx)
    tk = B.ticker(t, ctx)
    pie = B.pie(t, ctx)
    cuerpo_attrs = (f'data-medio="{esc(t["nombre"])}" data-api="{API}" '
                    f'data-site="{t["slug"]}" data-ticker-modo="{t["ticker"]}"')

    home_inner = arq.home(t, ctx, m)
    if '<h1' not in home_inner:
        home_inner = (f'<h1 class="solo-lector">{esc(t["nombre"])}, '
                      f'noticias de {esc(t["region"])}</h1>\n' + home_inner)
    index = (f'{head}\n<body {cuerpo_attrs}>\n'
             f'{cab}\n{nav}\n{tk}\n<main class="wrap">\n{home_inner}\n</main>\n{pie}\n{B.scripts()}\n</body>\n</html>\n')

    variante = t.get('articulo', 'clasico')
    lado = ''
    if variante == 'revista':
        lado = f'''<aside class="art-lado">
      <div class="bloque-head"><h2>Lo más leído</h2></div>
      <ol class="rank" id="art-rank"></ol>
      <div class="ed-cita"><span class="kicker">Editorial</span>
        <p>«{esc(ctx['lema'])}.»</p><span class="meta">{esc(t['firma'])}</span></div>
    </aside>'''
    articulo = f"""{B.head(t, ctx, titulo=f'Nota — {t["nombre"]}')}
<body {cuerpo_attrs} data-variante="{variante}">
{cab}
{nav}
{tk}
<div class="art-progreso" id="art-progreso" aria-hidden="true"></div>
<main class="art-shell art-{variante}">
  <nav class="art-migas"><a href="/">Portada</a> · <span>{esc(t['region'])}</span></nav>
  <div id="art-estado" class="art-estado">Cargando la nota…</div>
  <div class="art-grid">
  <article id="art-cuerpo" hidden>
    <header class="art-head">
      <span class="art-kicker" id="art-kicker">Región</span>
      <h1 id="art-titulo"></h1>
      <p class="art-deck" id="art-deck"></p>
      <div class="art-meta"><span>Por <strong id="art-autor">Redacción</strong></span><span>·</span><span id="art-fecha"></span><span>·</span><span id="art-lectura"></span></div>
    </header>
    <figure class="art-fig" id="art-fig"><div class="ph"><img alt=""></div><figcaption></figcaption></figure>
    <div class="art-body" id="art-body"></div>
    <div class="art-share">
      <a id="share-fb" href="#" target="_blank" rel="noopener">Compartir en Facebook</a>
      <a id="share-x" href="#" target="_blank" rel="noopener">Compartir en X</a>
      <a id="share-wa" href="#" target="_blank" rel="noopener">Enviar por WhatsApp</a>
      <button id="share-copiar" type="button">Copiar enlace</button>
    </div>
    <section class="art-relacionadas" id="art-relacionadas"></section>
  </article>
  {lado}
  </div>
</main>
{pie}
<script src="/app.js" defer></script>
<script src="/articulo.js" defer></script>
</body>
</html>
"""

    seccion = f"""{B.head(t, ctx, titulo=f'Sección — {t["nombre"]}')}
<body {cuerpo_attrs} data-vista="seccion">
{cab}
{nav}
{tk}
<main class="wrap">
  <header class="sec-cab"><div><span class="kicker">{esc(t['region'])}</span><h1 id="sec-titulo">Sección</h1>
    <p id="sec-desc">Las últimas notas de esta sección en {esc(t['nombre'])}.</p></div></header>
  <div class="grid-{t['variantes']['tarjetas']}" id="sec-grid" data-slot="grid" data-kind="{t['variantes']['tarjetas']}" data-n="24"></div>
  <p class="art-estado" id="sec-estado">Cargando notas…</p>
</main>
{pie}
{B.scripts()}
</body>
</html>
"""
    return {'index.html': index, 'tema.css': css,
            'app.js': (DIS / 'app.js').read_text(encoding='utf-8'),
            'articulo.js': (DIS / 'articulo.js').read_text(encoding='utf-8'),
            'articulo/index.html': articulo, 'seccion/index.html': seccion}


def sitio_dir(t):
    return BASE / 'tabasco-cms' / 'sites' / t['slug']


def render(t, dry=False, destino=None):
    ctx = {
        'lema': t['lema'], 'ciudad': t['ciudad'], 'firma': t['firma'],
        'secciones': t['secciones'], 'region': t['region'],
    }
    arq = cargar_arquetipo(t['arquetipo'])
    m = medir_texto(t)
    archivos = paginas(t, ctx, arq, m)
    js = (DIS / 'app.js').read_text(encoding='utf-8')
    art_js = (DIS / 'articulo.js').read_text(encoding='utf-8')
    sello = hashlib.md5((js + art_js + archivos['tema.css']).encode('utf-8')).hexdigest()[:8]
    for rel in list(archivos):
        if rel.endswith('.html'):
            h = archivos[rel]
            for activo in ('/tema.css', '/app.js', '/articulo.js'):
                h = h.replace(activo + '"', activo + '?v=' + sello + '"')
            archivos[rel] = h
    d = (Path(destino) / t['slug']) if destino else sitio_dir(t)
    if not d.exists():
        if not destino:
            return f'FALTA {d}'
        d.mkdir(parents=True, exist_ok=True)
    escrito = []
    for rel, contenido in archivos.items():
        f = d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        if f.exists() and f.read_text(encoding='utf-8') == contenido:
            continue
        if not dry:
            f.write_text(contenido, encoding='utf-8')
        escrito.append(rel)
    return f"{t['slug']:<26} {t['arquetipo']:<14} {' '.join(escrito) or 'sin cambios'}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site')
    ap.add_argument('--arquetipo')
    ap.add_argument('--todos', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--destino', help='carpeta alternativa para previsualizar')
    a = ap.parse_args()
    ids = json.loads((OUT / 'identidades.json').read_text(encoding='utf-8'))
    if a.site:
        ids = [i for i in ids if i['slug'] == a.site]
    elif a.arquetipo:
        ids = [i for i in ids if i['arquetipo'] == a.arquetipo]
    elif not a.todos:
        ap.error('indica --site, --arquetipo o --todos')
    for t in ids:
        print(render(t, a.dry_run, a.destino))


if __name__ == '__main__':
    main()
