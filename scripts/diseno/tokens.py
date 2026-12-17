#!/usr/bin/env python3
"""Identidades editoriales de los 19 sitios de Tabasco.

Cada sitio recibe un arquetipo de interfaz, una paleta, un par tipografico y
un juego de variantes (cabecera, navegacion, portada, tarjetas) que no se
repite en ningun otro sitio. El resultado se escribe en identidades.json y lo
consume render.py.

Reglas:
- El arquetipo viene declarado por sitio en sitios-tabasco.csv (intencion
  editorial), no por sorteo.
- Paletas y pares tipograficos se asignan con busqueda voraz: ninguna firma
  (arquetipo, fondo, acento, display) se repite, y un sitio del arquetipo
  'oscuro' solo puede tomar paleta oscura.
- El ticker es por sitio: 'breaking' (ultima hora) o 'mercados' (economia).
"""
import csv
import json
from collections import Counter
from pathlib import Path

from paletas import ARQUETIPOS, PALETAS, OSCUROS_FONDOS, FUENTES

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
CSV = BASE / 'sitios-tabasco.csv'
OUT = BASE / 'reportes' / 'diseno' / 'identidades.json'

CIUDAD = 'Tabasco'
DOMINIOS = {}  # slug -> host real, cuando el proyecto de Pages no tome el nombre

# Identidades editadas a mano que el algoritmo no reproduce: si se regenera
# identidades.json, estos campos se conservan tal cual (el resto se recalcula).
OVERRIDES = {
    'memesoposicion': {
        'zona': 'Tabasco',
        'region': 'Tabasco',
        'ciudad': 'Villahermosa',
        'lema': 'El humor que sí molesta al poder',
        'firma': 'Equipo Memes',
        'secciones': ['Portada', 'Memes', 'Política', 'Viral', 'Archivo'],
        'estructura': 'portada-memes',
        'articulo': 'galeria',
        'ticker': 'memes',
        'arquetipo': 'oscuro',
        'paleta': {'bg': '#0d0b10', 'surface': '#16131c', 'ink': '#f2eef7', 'muted': '#9a8fa8', 'line': '#2e2738', 'accent': '#ff3b6b', 'accent_ink': '#0d0b10', 'band': '#201a29'},
        'fuentes': {'display': 'Archivo Black', 'texto': 'Inter'},
        'variantes': {'cabecera': 'izquierda-lema', 'navegacion': 'riel-izquierdo', 'portada': 'rejilla-destacada', 'tarjetas': 'tarjeta-meme'},
    },
}

ESTRUCTURAS = {
    'broadsheet': ['dos-columnas', 'portada-clasica'],
    'tabloide': ['mosaico', 'barrio'],
    'revista': ['revista-sangre', 'indice'],
    'portal': ['portada-clasica', 'mosaico'],
    'investigacion': ['indice', 'cable'],
    'comunitario': ['barrio', 'dos-columnas'],
    'magazin': ['mosaico', 'revista-sangre'],
    'agencia': ['cable', 'indice'],
    'opinion': ['indice', 'dos-columnas'],
    'hiperlocal': ['barrio', 'mosaico'],
    'deportivo': ['mosaico', 'cable'],
    'oscuro': ['portada-clasica', 'cable'],
}

ZONAS = ['Tabasco', 'Centro', 'Cunduacán', 'Comalcalco', 'Cárdenas', 'Paraíso',
         'Nacajuca', 'Jalpa de Méndez', 'Teapa', 'Tacotalpa', 'Balancán',
         'Emiliano Zapata', 'Huimanguillo', 'Jonuta', 'Centla', 'Jalapa',
         'Tenosique', 'Macuspana', 'Chontalpa']

LEMAS = {
    'Tabasco': 'El estado entero, cada hora',
    'Centro': 'El corazón de Villahermosa',
    'Cunduacán': 'La tierra del cacao, sin filtros',
    'Comalcalco': 'El cacao y la costa, al día',
    'Cárdenas': 'La ciudad petrolera, de frente',
    'Paraíso': 'El mar y el puerto, siempre a tiempo',
    'Nacajuca': 'La voz de la Chontalpa profunda',
    'Jalpa de Méndez': 'El municipio que también informa',
    'Teapa': 'La sierra tabasqueña, municipio a municipio',
    'Tacotalpa': 'La sierra viva, entre ríos',
    'Balancán': 'La puerta del oriente tabasqueño',
    'Emiliano Zapata': 'El llano y el río, sin adornos',
    'Huimanguillo': 'La tierra grande, informada',
    'Jonuta': 'El río cuenta su historia',
    'Centla': 'Donde nace el Tabasco',
    'Jalapa': 'La sierra del cacao, al día',
    'Tenosique': 'La frontera del Usumacinta',
    'Macuspana': 'El petróleo y el río, al día',
    'Chontalpa': 'La región que mueve al estado',
}

CIUDADES = {
    'Tabasco': 'Villahermosa',
    'Centro': 'Villahermosa',
    'Cunduacán': 'Cunduacán',
    'Comalcalco': 'Comalcalco',
    'Cárdenas': 'Cárdenas',
    'Paraíso': 'Paraíso',
    'Nacajuca': 'Nacajuca',
    'Jalpa de Méndez': 'Jalpa de Méndez',
    'Teapa': 'Teapa',
    'Tacotalpa': 'Tacotalpa',
    'Balancán': 'Balancán',
    'Emiliano Zapata': 'Emiliano Zapata',
    'Huimanguillo': 'Huimanguillo',
    'Jonuta': 'Jonuta',
    'Centla': 'Frontera',
    'Jalapa': 'Jalapa',
    'Tenosique': 'Tenosique',
    'Macuspana': 'Macuspana',
    'Chontalpa': 'Cunduacán',
}

FIRMAS = {z: f'Redacción {z}' for z in ZONAS}

CABECERAS = ['centrada-filetes', 'izquierda-lema', 'caja-edicion', 'apilada-condensada',
             'serif-cursiva', 'partida-ciudad']
NAVEGACIONES = ['barra-completa', 'riel-izquierdo', 'pestanas-bloque', 'linea-separadores',
                'doble-fila', 'menu-desplegable']
PORTADAS = ['apertura-overlay', 'lead-mas-dos', 'tres-columnas', 'revista-partida', 'titulares-numerados']
TARJETAS = ['imagen-arriba', 'fila-horizontal', 'solo-texto', 'indice-numerado']

CLARAS = [i for i, p in enumerate(PALETAS) if p[0].lower() not in OSCUROS_FONDOS]
OSCURAS = [i for i, p in enumerate(PALETAS) if i not in CLARAS]


def secciones_de(zona, slug):
    """Solo secciones que el CMS puede servir: portada, la zona y generos reales."""
    base = ['Portada', zona, 'Policía', 'Política', 'Economía', 'Deportes']
    h = sum(map(ord, slug)) % 3
    if h == 0:
        base += ['Turismo', 'Cultura']
    elif h == 1:
        base.append('Turismo')
    else:
        base.append('Cultura')
    return base


def construir():
    filas = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
    assert len(filas) == 19, f'{len(filas)} filas en el CSV, se esperan 19'
    slugs = [r['Slug'] for r in filas]
    assert len(set(slugs)) == 19, 'slugs duplicados'
    for s in slugs:
        assert s.isalnum() and s == s.lower(), f'slug invalido: {s}'

    usados = set()          # firmas (arquetipo, bg, accent, display)
    paletas_usadas = set()  # (bg, accent) repetidos solo con otro arquetipo
    fuentes_usadas = Counter()
    n_oscuro = 0
    salida = []

    for i, r in enumerate(filas):
        slug, zona, arq = r['Slug'], r['Zona'], r['Arquetipo']
        assert arq in ARQUETIPOS, f'arquetipo desconocido {arq} en {slug}'
        assert zona in ZONAS, f'zona desconocida {zona} en {slug}'

        if arq == 'oscuro':
            pool = [OSCURAS[n_oscuro % len(OSCURAS)]]
            n_oscuro += 1
        else:
            pool = CLARAS

        elegido = None
        for paso in range(len(PALETAS)):
            pi = pool[(i * 7 + paso) % len(pool)]
            p = PALETAS[pi]
            for fi in range(len(FUENTES)):
                f = FUENTES[(i * 5 + fi) % len(FUENTES)]
                firma = (arq, p[0], p[5], f[0])
                if firma in usados:
                    continue
                if (p[0], p[5]) in paletas_usadas and fuentes_usadas[f[0]] > 1:
                    continue
                elegido = (p, f, firma)
                break
            if elegido:
                break
        assert elegido, f'sin combinacion libre para {slug}'
        paleta, fuentes, firma = elegido
        usados.add(firma)
        paletas_usadas.add((paleta[0], paleta[5]))
        fuentes_usadas[fuentes[0]] += 1

        # Dominio canónico del sitio: la misma fuente que canonical/og:url.
        # El correo de contacto se deriva de él, no se hardcodea.
        dominio = DOMINIOS.get(slug, slug + '.tabascomx.workers.dev')

        entrada = {
            'slug': slug,
            'nombre': r['Nombre'],
            'region': zona,          # render.py y base.py hablan de "region"
            'zona': zona,
            'ciudad': CIUDADES[zona],
            'cms': 'tabasco',
            'arquetipo': arq,
            'paleta': dict(zip(
                ['bg', 'surface', 'ink', 'muted', 'line', 'accent', 'accent_ink', 'band'],
                paleta)),
            'fuentes': {'display': fuentes[0], 'texto': fuentes[1]},
            'variantes': {
                'cabecera': CABECERAS[(i + 1) % len(CABECERAS)],
                'navegacion': NAVEGACIONES[(i * 5 + 1) % len(NAVEGACIONES)],
                'portada': PORTADAS[(i * 3 + 2) % len(PORTADAS)],
                'tarjetas': TARJETAS[(i * 3 + 1) % len(TARJETAS)],
            },
            'articulo': ['clasico', 'ancho', 'revista'][sum(map(ord, slug)) % 3],
            'estructura': ESTRUCTURAS[arq][sum(map(ord, slug)) % 2],
            'ticker': r['Ticker'] if r['Ticker'] in ('breaking', 'mercados', 'memes') else 'breaking',
            'lema': LEMAS[zona],
            'firma': FIRMAS[zona],
            'secciones': secciones_de(zona, slug),
            'contacto': 'contacto@' + dominio.removeprefix('www.'),
            'dominio': dominio,
        }
        entrada.update(OVERRIDES.get(slug, {}))
        entrada['contacto'] = 'contacto@' + dominio.removeprefix('www.')
        salida.append(entrada)
    return salida


if __name__ == '__main__':
    ids = construir()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(ids, ensure_ascii=False, indent=1), encoding='utf-8')
    combos = {(i['arquetipo'], tuple(i['paleta'].values()), i['fuentes']['display']) for i in ids}
    print(f'{len(ids)} identidades -> {OUT}')
    print(f'firmas unicas arquetipo+paleta+display: {len(combos)}')
    print('arquetipos:', dict(Counter(i['arquetipo'] for i in ids)))
    print('ticker:', dict(Counter(i['ticker'] for i in ids)))
    print('zonas:', dict(Counter(i['zona'] for i in ids)))
