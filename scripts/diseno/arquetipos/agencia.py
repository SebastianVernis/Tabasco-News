"""Arquetipo: Agencia de noticias.

Servicio de cable: densidad máxima, dos columnas de despachos, etiqueta de
sección y hora en cada línea, miniaturas en gris y cero adornos. La cinta de
última hora no es un apéndice: es la pieza que abre la edición.
"""
from html import escape as esc

import base as B


def _h1(t, ctx, portada):
    """La portada de titulares no trae h1; se conserva uno solo, oculto."""
    if portada == 'titulares-numerados':
        return (f'<h1 class="solo-lector">El cable de {esc(ctx["region"])}'
                f' — {esc(t["nombre"])}</h1>')
    return ''


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'agencia')
