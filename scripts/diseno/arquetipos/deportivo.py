"""Arquetipo: Diario deportivo.

Retícula de dos planas iguales separadas por un filete de acento, franja de
titulares inclinada a sangre, tabla de resultados con cifras tabulares y banda
de cierre negra con el borde superior en diagonal. Titulares en caja alta de
una línea, imágenes recortadas en diagonal y contraste duro: nada de cursivas
ni de serif suave.
"""
from html import escape as esc
import base as B


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'deportivo')
