"""Arquetipo: Clásico de provincia.

Periódico impreso llevado a pantalla: cabecera centrada, filetes dobles,
retícula de tres columnas con reglas verticales, titulares serif y mucha
densidad informativa. El color aparece sólo en el acento.
"""
from html import escape as esc
import base as B


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'broadsheet')
