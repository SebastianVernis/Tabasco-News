"""Arquetipo: Semanario de opinión.

La firma manda sobre la noticia. Un cuaderno de opinión en papel: riel de
monogramas con el consejo de redacción, apertura con la pieza de la semana,
cita a gran cuerpo, columnas con filetes gruesos, cartas de lectores y un
debate numerado. Pocas imágenes: el texto se compone, no se ilustra.
"""
from html import escape as esc
import base as B


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'opinion')
