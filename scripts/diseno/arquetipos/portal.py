"""Arquetipo: Portal digital.

Portal de toda la vida bien hecho: barra superior fija, riel de secciones
siempre a la vista, franja «en vivo», columna de últimas, «lo más leído» y
tarjetas limpias. Densidad media y lectura rápida; nada que no ayude a
encontrar la nota.
"""
from html import escape as esc
from urllib.parse import quote
import base as B

SERVICIOS = [
    ('/seccion/?s=economía', 'Precios del campo'),
    ('/seccion/?s=municipios', 'Trámites y cabildo'),
    ('/seccion/?s=cultura', 'Cartelera de la semana'),
    ('/seccion/?s=deportes', 'Marcadores locales'),
    ('/contacto.html', 'Mandar una denuncia'),
    ('/seccion/?s=región', 'Servicio social y becas'),
]


def _riel(t, ctx):
    actual = ctx['secciones'][1] if len(ctx['secciones']) > 1 else 'Región'
    enlaces = ''.join(
        f'<a class="pt-riel-a{" activo" if s == actual else ""}" href="/seccion/?s={quote(s.lower())}">{esc(s)}</a>'
        for s in ctx['secciones'])
    return f"""<aside class="pt-riel">
  <div class="pt-riel-tit">Secciones</div>
  <nav class="pt-riel-nav" aria-label="Secciones">{enlaces}</nav>
  <div class="pt-riel-pie">
    <span class="pt-sello">Edición digital</span>
    <p>{esc(ctx['ciudad'])}</p>
    <p class="pt-riel-hora">Actualizado <span data-hoy></span></p>
  </div>
</aside>"""


def _vivo(t):
    return """<section class="pt-vivo" aria-label="Última hora">
  <div class="pt-vivo-head"><span class="pt-punto" aria-hidden="true"></span>
    <div><strong>En vivo</strong><span>Seguimiento de la jornada</span></div>
  </div>
  <div class="pt-vivo-grid" data-slot="vivo" data-kind="brief" data-n="3"></div>
</section>"""


def _servicio(t):
    enlaces = ''.join(f'<a href="{u}">{esc(n)}</a>' for u, n in SERVICIOS)
    return f"""<div class="pt-servicio">
  <div class="pt-riel-tit">Servicios</div>
  {enlaces}
</div>"""


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'portal')
