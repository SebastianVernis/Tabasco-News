"""Arquetipo: Nativo digital nocturno.

Lectura de noche: fondo profundo, acento neón, tipografía grande y apretada,
tarjetas de vidrio con borde luminoso. Dos módulos propios —tendencias y
explicadores— y un radar de última hora para quien entra cada hora.
"""
from html import escape as esc
from urllib.parse import quote
import base as B


def _tendencias(t, ctx):
    return f"""<aside class="os-tend">
  <div class="os-tend-head"><h2>Tendencias</h2><span class="os-chip">Ahora</span></div>
  <ol class="rank" data-slot="tendencias" data-kind="rank" data-n="6"></ol>
  <p class="os-tend-pie">Lo que más se está leyendo en {esc(ctx['region'])} esta noche.</p>
</aside>"""


def _explicadores(t, ctx):
    return f"""<section class="bloque os-expli">
  <div class="bloque-head"><h2>Explicadores</h2><a class="mas" href="/seccion/?s=región">Todo el archivo</a></div>
  <p class="os-expli-intro">Lo complejo de la región, en tres minutos y sin jerga.</p>
  <div class="os-expli-grid" data-slot="expli" data-kind="solo-texto" data-n="3"></div>
</section>"""


def _nota_firma(t, ctx):
    return f"""<div class="os-cita">
  <span class="kicker">Columna de la noche</span>
  <p>«La región no necesita más ruido: necesita que alguien se quede a leer hasta la última línea.»</p>
  <span class="meta">{esc(t['firma'])} · {esc(ctx['ciudad'])}</span>
  <a class="os-cita-link" href="/seccion/?s=opinión">Leer las firmas de la semana</a>
</div>"""


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'oscuro')
