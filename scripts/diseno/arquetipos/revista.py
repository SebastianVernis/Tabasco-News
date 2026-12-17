"""Arquetipo: Revista de autor.

Publicación de autor: retícula asimétrica, display a gran cuerpo, capitular de
apertura, cita a página completa y aire de sobra. Una nota manda y el resto
acompaña; el ritmo se pide lento, nunca urgente.
"""
from datetime import date
from html import escape as esc
from urllib.parse import quote

import base as B

MESES = ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio',
         'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre')


def _edicion():
    """Número y fecha de la edición, fijados al construir la portada."""
    hoy = date.today()
    return f'N.º {hoy.isocalendar()[1]:02d}', f'{MESES[hoy.month - 1]} de {hoy.year}'


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'revista')
