"""Arquetipo: Unidad de investigación.

No es un feed: es un índice de expedientes. Blanco y negro, filetes de un
píxel, números en caja, fichas de datos y notas metodológicas. La foto se
presenta como placa documental (grayscale) y el texto manda sobre la imagen.
"""
from html import escape as esc

import base as B


def _h1(t, ctx, portada):
    """La portada de titulares no trae h1; se conserva uno solo, oculto."""
    if portada == 'titulares-numerados':
        return (f'<h1 class="solo-lector">Investigaciones de {esc(ctx["region"])}'
                f' — {esc(t["nombre"])}</h1>')
    return ''


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'investigacion')
