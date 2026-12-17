"""Arquetipo: Tabloide popular.

Periódico de calle: cintillo de urgencia, titulares en caja alta y cuerpo
enorme, cabezas de sección en caja de acento, banda negra a sangre y un
bloque invertido. Retícula de dos columnas desiguales (2.15fr / 1fr) con
listas apretadas separadas por filetes gruesos: densidad alta, cero aire.
"""
from html import escape as esc
import base as B


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'tabloide')
