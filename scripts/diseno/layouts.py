#!/usr/bin/env python3
"""Composiciones de portada: seis arquitecturas de pagina distintas.

El arquetipo decide el tono visual (paleta, tipografia, filetes) y esta capa
decide la estructura: cuantas columnas, si hay barra lateral, si la portada
abre con foto, si el cuerpo es un cable cronologico o un indice tipografico.
Sin esto, todos los sitios comparten la misma reticula y solo cambian colores.
"""
from html import escape as esc
from urllib.parse import quote

import base as B

# estructura por arquetipo
POR_ARQUETIPO = {
    'broadsheet': 'dos-columnas',
    'tabloide': 'mosaico',
    'revista': 'revista-sangre',
    'portal': 'portada-clasica',
    'investigacion': 'indice',
    'comunitario': 'barrio',
    'magazin': 'mosaico',
    'agencia': 'cable',
    'opinion': 'indice',
    'hiperlocal': 'barrio',
    'deportivo': 'mosaico',
    'oscuro': 'portada-clasica',
}

CITA = '«El periodismo local no compite por velocidad: compite por estar cerca.»'


def _bloque(t, ctx, titulo, slot, n=6, kind=None, clase='', enlace=None):
    kind = kind or t['variantes']['tarjetas']
    n = max(3, n + (sum(map(ord, t['slug'] + slot)) % 3) - 1)
    href = enlace or f"/seccion/?s={quote(titulo.lower())}"
    return f"""<section class="bloque {clase}">
  <div class="bloque-head"><h2>{esc(titulo)}</h2><a class="mas" href="{href}">Ver todo</a></div>
  <div class="grid-{kind}" data-slot="{slot}" data-kind="{kind}" data-n="{n}"></div>
</section>"""


def _cita(t, ctx):
    return f"""<div class="ed-cita">
  <span class="kicker">Editorial</span>
  <p>{CITA}</p>
  <span class="meta">{esc(t['firma'])}</span>
</div>"""


def _servicio(t, ctx):
    return f"""<div class="ed-servicio">
  <div class="bloque-head"><h2>Servicio</h2></div>
  <ul>
    <li><a href="/seccion/?s=economía">Precios y campo</a></li>
    <li><a href="/seccion/?s=deportes">Deportes locales</a></li>
    <li><a href="/contacto.html">Mandar una carta</a></li>
    <li><a href="/acerca-de.html">Quiénes somos</a></li>
  </ul>
</div>"""


def _agenda(t, ctx):
    return f"""<div class="ed-agenda">
  <div class="bloque-head"><h2>Agenda de la zona</h2></div>
  <ul>
    <li><strong>Hoy</strong><span>Cabildo, sesión ordinaria · 10:00</span></li>
    <li><strong>Mañana</strong><span>Mercado de Santa Ana, jornada cultural</span></li>
    <li><strong>Fin de semana</strong><span>Feria artesanal y vaquería</span></li>
  </ul>
  <div class="ed-agenda-pie"><a href="/contacto.html">Mandar un aviso →</a></div>
</div>"""


def dos_columnas(t, ctx, m):
    """Diario de provincia: apertura con foto, cuerpo a dos columnas y lateral."""
    return f"""{B.hero(t['variantes']['portada'], t)}
<div class="ed-dos">
  <div class="ed-main">
    {_bloque(t, ctx, 'La zona, al día', 'ultimas', n=6)}
    <section class="bloque ed-par">
      <div>
        <div class="bloque-head"><h2>Municipios</h2><a class="mas" href="/seccion/?s={quote(t['region'].lower())}">Todas</a></div>
        <div class="ed-lista" data-slot="municipios" data-kind="brief" data-n="4"></div>
      </div>
      <div>
        <div class="bloque-head"><h2>Cultura</h2><a class="mas" href="/seccion/?s=cultura">Todas</a></div>
        <div class="ed-lista" data-slot="cultura" data-kind="brief" data-n="4"></div>
      </div>
    </section>
  </div>
  <aside class="ed-lado">
    {B.mas_leido(t, ctx, 5)}
    {_cita(t, ctx)}
    {_servicio(t, ctx)}
  </aside>
</div>
{B.opinion_band(t, ctx)}
{_bloque(t, ctx, 'Economía y campo', 'economia', n=4, kind='indice-numerado')}
{B.newsletter(t, ctx)}"""


def mosaico(t, ctx, m):
    """Portal de mosaico: una pieza grande, cuatro breves y dos columnas de texto."""
    return f"""{B.hero(t['variantes']['portada'], t)}
<section class="ed-bento">
  <div class="ed-bento-grande" data-slot="bento-grande" data-kind="imagen-arriba" data-n="1"></div>
  <div class="ed-bento-chico" data-slot="bento-chico" data-kind="brief" data-n="4"></div>
  <div class="ed-bento-texto" data-slot="bento-texto" data-kind="solo-texto" data-n="2"></div>
</section>
{_bloque(t, ctx, 'En la ciudad', 'ciudad', n=4, kind='fila-horizontal')}
{B.opinion_band(t, ctx)}
<section class="ed-tres">
  <div data-slot="tres-a" data-kind="imagen-arriba" data-n="3"></div>
  <div class="ed-rank-caja">{B.mas_leido(t, ctx, 5)}</div>
</section>
{B.newsletter(t, ctx)}"""


def cable(t, ctx, m):
    """Cable de agencia: columna cronologica, sin fotos en el listado."""
    return f"""<div class="ed-cable">
  <section class="ed-cable-cuerpo">
    <header class="ed-cable-cab">
      <span class="kicker">Cable · {esc(t['region'])}</span>
      <h1>Última hora</h1>
      <span class="ed-cable-hoy" data-hoy></span>
    </header>
    <div class="ed-cable-lista" data-slot="cable" data-kind="row" data-n="10"></div>
  </section>
  <aside class="ed-cable-lado">
    {B.mas_leido(t, ctx, 6)}
    {_cita(t, ctx)}
  </aside>
</div>
{_bloque(t, ctx, 'Contexto', 'contexto', n=4, kind='solo-texto')}
{B.newsletter(t, ctx)}"""


def indice(t, ctx, m):
    """Indice tipografico: sin apertura fotografica, manda el titular."""
    return f"""<section class="ed-indice">
  <div class="ed-indice-cab">
    <span class="kicker">La edición de hoy</span>
    <h1>{esc(t['nombre'])}</h1>
    <p>{esc(t['lema'])} · {esc(t['ciudad'])}</p>
  </div>
  <div class="ed-indice-lista" data-slot="indice" data-kind="indice-numerado" data-n="8"></div>
</section>
<section class="ed-doble">
  <div>
    <div class="bloque-head"><h2>Policía</h2><a class="mas" href="/seccion/?s=polic%C3%ADa">Ver sección</a></div>
    <div class="ed-lista" data-slot="policia" data-kind="brief" data-n="4"></div>
  </div>
  <div>
    <div class="bloque-head"><h2>Economía</h2><a class="mas" href="/seccion/?s=econom%C3%ADa">Ver sección</a></div>
    <div class="ed-lista" data-slot="economia" data-kind="brief" data-n="4"></div>
  </div>
  <div class="ed-rank-caja">{B.mas_leido(t, ctx, 5)}</div>
</section>
{B.opinion_band(t, ctx)}
{_bloque(t, ctx, 'Cultura', 'cultura', n=3, kind='imagen-arriba')}
{B.newsletter(t, ctx)}"""


def revista_sangre(t, ctx, m):
    """Revista a sangre: foto de apertura a todo el ancho y piezas apiladas."""
    return f"""<section class="ed-sangre">
  {B.hero('apertura-overlay', t)}
</section>
<section class="ed-stack">
  <div data-slot="stack-a" data-kind="stack" data-n="2"></div>
  {_cita(t, ctx)}
  <div data-slot="stack-b" data-kind="stack" data-n="2"></div>
</section>
{_bloque(t, ctx, 'Reportajes', 'reportajes', n=3, kind='imagen-arriba')}
<section class="ed-doble ed-doble-2">
  <div>
    <div class="bloque-head"><h2>Turismo</h2><a class="mas" href="/seccion/?s=turismo">Ver sección</a></div>
    <div class="ed-lista" data-slot="turismo" data-kind="brief" data-n="4"></div>
  </div>
  <div class="ed-rank-caja">{B.mas_leido(t, ctx, 6)}</div>
</section>
{B.newsletter(t, ctx)}"""


def barrio(t, ctx, m):
    """Boletin de barrio: agenda, servicios y tarjetas pequenas."""
    return f"""{B.hero(t['variantes']['portada'], t)}
<section class="ed-barrio">
  <div class="ed-barrio-agenda">{_agenda(t, ctx)}</div>
  <div class="ed-barrio-cuerpo">
    <div class="bloque-head"><h2>Lo que pasa en {esc(t['region'])}</h2></div>
    <div class="ed-lista" data-slot="barrio" data-kind="brief" data-n="6"></div>
  </div>
  <aside class="ed-barrio-lado">
    {B.mas_leido(t, ctx, 5)}
    {_servicio(t, ctx)}
  </aside>
</section>
{_bloque(t, ctx, 'En corto', 'encorto', n=3, kind='imagen-arriba')}
{B.newsletter(t, ctx)}"""


def portada_clasica(t, ctx, m):
    """Portada digital: apertura, rejilla de tarjetas y banda de opinion."""
    return f"""{B.hero(t['variantes']['portada'], t)}
{_bloque(t, ctx, 'Últimas noticias', 'ultimas', n=9)}
<section class="ed-doble">
  <div>
    <div class="bloque-head"><h2>{esc(t['region'])}</h2><a class="mas" href="/seccion/?s={quote(t['region'].lower())}">Ver sección</a></div>
    <div class="ed-lista" data-slot="zona" data-kind="brief" data-n="4"></div>
  </div>
  <div class="ed-rank-caja">{B.mas_leido(t, ctx, 5)}</div>
</section>
{B.opinion_band(t, ctx)}
{_bloque(t, ctx, 'Deportes', 'deportes', n=3, kind='solo-texto')}
{B.newsletter(t, ctx)}"""


COMPOSICIONES = {
    'dos-columnas': dos_columnas,
    'mosaico': mosaico,
    'cable': cable,
    'indice': indice,
    'revista-sangre': revista_sangre,
    'barrio': barrio,
    'portada-clasica': portada_clasica,
}


def componer(t, ctx, m, arquetipo):
    nombre = POR_ARQUETIPO.get(arquetipo, t.get('estructura') or 'portada-clasica')
    if t.get('estructura') in COMPOSICIONES:
        nombre = t['estructura']
    cuerpo = COMPOSICIONES[nombre](t, ctx, m)
    return f'<div class="ed ed-{nombre} ed-arq-{arquetipo}">\n{cuerpo}\n</div>'
