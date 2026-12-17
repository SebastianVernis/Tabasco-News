"""Arquetipo: Magazín regional.

Foto grande, bloques de color y cifras que se leen desde lejos. La portada se
arma como una revista de domingo: una apertura potente, una banda de números,
la foto de la semana y módulos de servicio. Más pop que la revista de autor,
pero igual de cuidado.
"""
from html import escape as esc

import base as B


def _cifras(t, ctx):
    """Cifras fijas de Tabasco y de la edición: se leen como módulo, no como dato duro."""
    datos = [
        ('106', 'municipios', 'en todo Tabasco'),
        ('995', 'mil habitantes', 'en Tabasco (INEGI 2020)'),
        ('47', 'comisarías', 'bajo el ayuntamiento'),
        (f"{len(ctx['secciones'])}", 'secciones', 'cada semana'),
    ]
    return ''.join(
        f'<div class="mz-cifra"><span class="mz-num">{n}</span>'
        f'<span class="mz-et">{esc(et)}</span><span class="mz-pie">{esc(pie)}</span></div>'
        for n, et, pie in datos)


def _agenda():
    dias = [
        ('Lun', 'Cabildo y servicios', 'Lo que discute el ayuntamiento esta semana.'),
        ('Mié', 'Mercado y tianguis', 'Precios, cosecha y lo que llega de la sierra.'),
        ('Vie', 'Cultura y talleres', 'Música, talleres y lo que abre sus puertas.'),
        ('Dom', 'Deporte y fiesta', 'La cancha, la banda y la comunidad.'),
    ]
    return ''.join(
        f'<li><span class="mz-dia">{d}</span><div><strong>{esc(tit)}</strong>'
        f'<p>{esc(txt)}</p></div></li>' for d, tit, txt in dias)


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'magazin')
