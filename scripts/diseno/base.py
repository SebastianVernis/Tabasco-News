#!/usr/bin/env python3
"""Piezas compartidas del sistema editorial de Tabasco: cabecera, navegacion,
portada, tarjetas, pie, ticker, JS y CSS base. Los arquetipos solo aportan su
CSS y el orden de los bloques; todo lo demas sale de aqui para que la reticula
sea consistente sin que los sitios se parezcan.
"""
from html import escape as esc
from urllib.parse import quote

API = 'https://tabasco-cms.tabascomx.workers.dev'

TICKER_LABEL = {'breaking': 'Última hora', 'mercados': 'Mercados'}


def google_fonts(fuentes):
    fam = sorted({fuentes['display'], fuentes['texto']})
    q = '&'.join('family=' + f.replace(' ', '+') + ':wght@300;400;500;600;700;800;900' for f in fam)
    return f'https://fonts.googleapis.com/css2?{q}&display=swap'


def head(t, ctx, titulo=None, desc=None, extra_css='', canonical=None):
    titulo = titulo or f"{t['nombre']} — {ctx['lema']}"
    desc = desc or f"Noticias de la zona {t['region']}: {ctx['lema']}. {t['nombre']}, periodismo local independiente."
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta id="page-desc" name="description" content="{esc(desc)}">
<meta id="og-title" property="og:title" content="{esc(titulo)}">
<meta id="og-desc" property="og:description" content="{esc(desc)}">
<meta id="og-image" property="og:image" content="https://{t['dominio']}/og.jpg">
<meta id="og-url" property="og:url" content="https://{t['dominio']}/">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:site_name" content="{esc(t['nombre'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{t['paleta']['bg']}">
<link rel="canonical" href="{canonical or f"https://{t['dominio']}/"}">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="{API}">
<link href="{google_fonts(t['fuentes'])}" rel="stylesheet">
<link rel="stylesheet" href="/tema.css">
{extra_css}
</head>"""


def cabecera(t, ctx):
    v = t['variantes']['cabecera']
    nombre = esc(t['nombre'])
    fecha = '<span data-hoy></span>'
    edicion = f"Edición {esc(t['region'])}"
    lema = esc(ctx['lema'])
    if v == 'centrada-filetes':
        return f"""<header class="mast mast-centrada">
  <div class="mast-top"><span>{edicion}</span><span>{fecha}</span><span>{esc(t['ciudad'])}</span></div>
  <div class="mast-mid"><a class="wordmark" href="/">{nombre}</a></div>
  <div class="mast-lema">{lema}</div>
</header>"""
    if v == 'izquierda-lema':
        return f"""<header class="mast mast-izquierda">
  <div class="mast-row">
    <a class="wordmark" href="/">{nombre}</a>
    <div class="mast-lema">{lema}<span class="mast-city">{esc(t['ciudad'])} · {fecha}</span></div>
  </div>
</header>"""
    if v == 'caja-edicion':
        return f"""<header class="mast mast-caja">
  <div class="mast-row">
    <span class="mast-edicion">{edicion}</span>
    <a class="wordmark" href="/">{nombre}</a>
    <span class="mast-fecha">{fecha}</span>
  </div>
  <div class="mast-lema">{lema}</div>
</header>"""
    if v == 'apilada-condensada':
        return f"""<header class="mast mast-apilada">
  <a class="wordmark" href="/">{nombre}</a>
  <div class="mast-sub"><span>{lema}</span><span>{fecha}</span></div>
</header>"""
    if v == 'serif-cursiva':
        return f"""<header class="mast mast-cursiva">
  <div class="mast-top"><span>{esc(t['ciudad'])}</span><span>{fecha}</span></div>
  <a class="wordmark" href="/">{nombre}</a>
  <div class="mast-lema"><span class="rule"></span>{lema}<span class="rule"></span></div>
</header>"""
    return f"""<header class="mast mast-partida">
  <div class="mast-half">
    <a class="wordmark" href="/">{nombre}</a>
    <span class="mast-lema">{lema}</span>
  </div>
  <div class="mast-half mast-right">
    <strong>{esc(t['ciudad'])}</strong>
    <span>{edicion} · {fecha}</span>
  </div>
</header>"""


def navegacion(t, ctx):
    v = t['variantes']['navegacion']

    def liga(s):
        return '<a href="/">%s</a>' % esc(s) if s == 'Portada' else \
            '<a href="/seccion/?s=%s">%s</a>' % (quote(s.lower()), esc(s))

    items = ''.join(liga(s) for s in ctx['secciones'])
    busca = '<button class="nav-busca" type="button" aria-label="Buscar">Buscar</button>'
    if v == 'riel-izquierdo':
        return f"""<nav class="nav nav-riel" aria-label="Secciones">
  <div class="nav-inner">{items}</div>{busca}
</nav>"""
    if v == 'pestanas-bloque':
        return f"""<nav class="nav nav-pestanas" aria-label="Secciones">
  <div class="nav-inner">{''.join(f'<a class="tab" href="/seccion/?s={quote(s.lower())}">{esc(s)}</a>' for s in ctx['secciones'])}</div>
</nav>"""
    if v == 'linea-separadores':
        return f"""<nav class="nav nav-linea" aria-label="Secciones"><div class="nav-inner">{items}</div></nav>"""
    if v == 'doble-fila':
        mitad = len(ctx['secciones']) // 2 + 1
        uno = ''.join(liga(s) for s in ctx['secciones'][:mitad])
        dos = ''.join(liga(s) for s in ctx['secciones'][mitad:])
        return f"""<nav class="nav nav-doble" aria-label="Secciones">
  <div class="nav-inner">{uno}</div><div class="nav-inner nav-second">{dos}</div>
</nav>"""
    if v == 'menu-desplegable':
        return f"""<nav class="nav nav-menu" aria-label="Secciones">
  <button class="nav-toggle" type="button" aria-expanded="false">Secciones</button>
  <div class="nav-inner">{items}</div>{busca}
</nav>"""
    return f"""<nav class="nav nav-barra" aria-label="Secciones"><div class="nav-inner">{items}</div>{busca}</nav>"""


def ticker(t, ctx):
    """Ticker por sitio: 'breaking' toma los ultimos titulares; 'mercados'
    toma tipo de cambio y titulares de economia. El modo viaja en el HTML y
    lo resuelve app.js."""
    modo = t.get('ticker', 'breaking')
    label = TICKER_LABEL.get(modo, 'Última hora')
    return (f'<div class="ticker" data-ticker data-modo="{modo}">'
            f'<span class="ticker-label">{label}</span>'
            f'<div class="ticker-track"><span class="ticker-items">Cargando…</span></div></div>')


def hero(v, t):
    """Portada: cinco composiciones. Los datos los inyecta app.js por slot."""
    if v == 'apertura-overlay':
        return """<section class="hero hero-overlay">
  <a class="slot-lead" data-slot="lead" data-kind="overlay" href="/"><figure class="ph"></figure>
    <div class="lead-txt"><span class="kicker" data-kicker></span><h1 data-title></h1><p data-deck></p><span class="byline" data-meta></span></div>
  </a>
  <div class="hero-side">
    <div class="side-head">En esta edición</div>
    <div data-slot="side" data-kind="row" data-n="4"></div>
  </div>
</section>"""
    if v == 'lead-mas-dos':
        return """<section class="hero hero-lead2">
  <a class="slot-lead" data-slot="lead" data-kind="lead" href="/"><figure class="ph"></figure>
    <div class="lead-txt"><span class="kicker" data-kicker></span><h1 data-title></h1><p data-deck></p><span class="byline" data-meta></span></div>
  </a>
  <div class="hero-two" data-slot="two" data-kind="stack" data-n="2"></div>
</section>"""
    if v == 'tres-columnas':
        return """<section class="hero hero-3col">
  <a class="slot-lead" data-slot="lead" data-kind="lead" href="/"><figure class="ph"></figure>
    <div class="lead-txt"><span class="kicker" data-kicker></span><h1 data-title></h1><p data-deck></p><span class="byline" data-meta></span></div>
  </a>
  <div class="hero-col" data-slot="col1" data-kind="brief" data-n="3"></div>
  <div class="hero-col" data-slot="col2" data-kind="brief" data-n="3"></div>
</section>"""
    if v == 'revista-partida':
        return """<section class="hero hero-revista">
  <div class="hero-copy"><span class="kicker" data-kicker></span>
    <a class="slot-lead" data-slot="lead" data-kind="lead-text" href="/"><h1 data-title></h1><p data-deck></p><span class="byline" data-meta></span></a>
    <a class="hero-more" href="#ultimas">Seguir leyendo →</a>
  </div>
  <a class="hero-img" data-slot="lead" data-kind="lead-img" href="/"><figure class="ph"></figure><span class="credit" data-credit></span></a>
</section>"""
    return """<section class="hero hero-numeros">
  <div class="hero-head"><span class="kicker">Lo esencial</span><h2>Los titulares del día</h2></div>
  <div data-slot="numeros" data-kind="index" data-n="6"></div>
</section>"""


def seccion_ultimas(t, ctx, titulo='Últimas noticias', n=9, kind=None, clase=''):
    kind = kind or t['variantes']['tarjetas']
    return f"""<section class="bloque {clase}" id="ultimas">
  <div class="bloque-head"><h2>{esc(titulo)}</h2><a class="mas" href="/seccion/?s={quote(t['region'].lower())}">Ver todo</a></div>
  <div class="grid-{kind}" data-slot="grid" data-kind="{kind}" data-n="{n}"></div>
</section>"""


def mas_leido(t, ctx, n=5):
    return f"""<aside class="mas-leido">
  <div class="bloque-head"><h2>Lo más leído</h2></div>
  <ol class="rank" data-slot="rank" data-kind="rank" data-n="{n}"></ol>
</aside>"""


def opinion_band(t, ctx):
    return """<section class="bloque bloque-opinion">
  <div class="bloque-head"><h2>Opinión</h2><span class="firma">Firmas de la zona</span></div>
  <div class="grid-opinion" data-slot="opinion" data-kind="quote" data-n="3"></div>
</section>"""


def newsletter(t, ctx):
    return f"""<section class="boletin">
  <div><h2>El resumen de {esc(t['region'])}, en tu correo</h2>
  <p>Cada mañana, lo que importa de la zona. Sin ruido.</p></div>
  <form class="boletin-form" onsubmit="return false"><input type="email" placeholder="tu@correo.mx" aria-label="Correo electrónico"><button type="submit">Suscribirme</button></form>
</section>"""


def pie(t, ctx):
    sec = ''.join(f'<a href="/seccion/?s={quote(s.lower())}">{esc(s)}</a>' for s in ctx['secciones'])
    return f"""<footer class="pie">
  <div class="pie-grid">
    <div class="pie-marca"><span class="wordmark">{esc(t['nombre'])}</span>
      <p>{esc(ctx['lema'])}.</p><p class="pie-firma">{esc(t['firma'])} · {esc(t['ciudad'])}</p></div>
    <div><h3>Secciones</h3>{sec}</div>
    <div><h3>Medio</h3><a href="/acerca-de.html">Quiénes somos</a><a href="/contacto.html">Contacto</a><a href="/privacidad.html">Aviso de privacidad</a><a href="/terminos.html">Términos de uso</a><a href="/rss.xml">RSS</a></div>
    <div><h3>Edición</h3><p>{esc(t['region'])}</p><p>{esc(t['ciudad'])}</p><p>Tabasco, México</p></div>
  </div>
  <div class="pie-base"><span>© <span data-year></span> {esc(t['nombre'])}. Todos los derechos reservados.</span>
  <span>Hecho en Tabasco · Periodismo local</span></div>
</footer>"""


def scripts(article=False):
    s = '<script src="/app.js" defer></script>'
    if article:
        s = '<script src="/articulo.js" defer></script>'
    return s
