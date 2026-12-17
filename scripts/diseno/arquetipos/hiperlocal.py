"""Arquetipo: Portal hiperlocal.

Puerta de barrio: chips de municipios y colonias arriba, bloques por zona y
lenguaje de calle. Retícula densa de entradillas cortas —foto chica, título
corto, hora— y navegación por territorio antes que por sección.

El color se usa como señal (chip activo, barra de zona) y la tipografía va en
caja alta y cuerpos chicos: se lee de pie, en el teléfono.
"""
from html import escape as esc
from urllib.parse import quote

import base as B

MUNICIPIOS = {
    'Cañada': ['Teotitlán de Flores Magón', 'Huautla de Jiménez', 'Cuicatlán',
               'San José Tenango', 'Santa María Tecomavaca'],
    'Costa': ['Puerto Escondido', 'Huatulco', 'Pochutla', 'Pinotepa Nacional', 'Río Grande'],
    'Istmo': ['Juchitán', 'Tehuantepec', 'Salina Cruz', 'Ciudad Ixtepec',
              'Matías Romero', 'Unión Hidalgo'],
    'Mixteca': ['Huajuapan', 'Tlaxiaco', 'Nochixtlán', 'Putla', 'Chalcatongo'],
    'Papaloapan': ['Tuxtepec', 'Loma Bonita', 'Acatlán', 'Valle Nacional', 'San José Independencia'],
    'Sierra Norte': ['Ixtlán de Juárez', 'Villa Alta', 'Guelatao', 'Capulálpam', 'San Juan Tepanzacoalco'],
    'Sierra Sur': ['Miahuatlán', 'Juxtlahuaca', 'Sola de Vega', 'Zenzontepec', 'Teojomulco'],
    'Valles Centrales': ['Centro', 'Xoxocotlán', 'Tlacolula', 'Etla', 'Zaachila', 'Coyotepec'],
}

SERVICIOS = [
    ('Agua', 'Comité de agua potable · 9:00 a 15:00'),
    ('Luz', 'CFE 071 · reporta el poste'),
    ('Mercado', '6:00 a 15:00, todos los días'),
    ('Clínica', 'Centro de salud, turno matutino'),
    ('Taxi y colectivo', 'Sitio de la plaza, 24 horas'),
]


def _indice_ciudad(t, lista):
    """Posición del municipio del sitio dentro de la lista regional."""
    ciudad = t['ciudad'].lower()
    for i, nombre in enumerate(lista):
        if len(nombre) > 4 and nombre.lower() in ciudad:
            return i
    return None


def _zonas(t, ctx):
    """Tres territorios de la región; el del sitio va primero."""
    lista = list(MUNICIPIOS.get(ctx['region'], MUNICIPIOS['Valles Centrales']))
    i = _indice_ciudad(t, lista)
    if i is not None:
        lista.insert(0, lista.pop(i))
    zonas = lista[:3]
    bloques = ''.join(f"""<section class="hl-zona">
      <div class="hl-zona-head">
        <h2><a href="/seccion/?s={quote(z.lower())}">{esc(z)}</a></h2>
        <a class="hl-zona-mas" href="/seccion/?s={quote(z.lower())}">Todo</a>
      </div>
      <div class="hl-zona-lista" data-slot="zona-{i}" data-kind="row" data-n="3"></div>
    </section>""" for i, z in enumerate(zonas))
    return f"""<section class="hl-zonas" aria-label="Bloques por zona">
  <div class="hl-zonas-head"><h2>Por zona</h2>
    <span>Lo que pasa en cada municipio, sin mezclar</span></div>
  <div class="hl-zonas-grid">{bloques}</div>
</section>"""


def _chips(t, ctx):
    lista = MUNICIPIOS.get(ctx['region'], MUNICIPIOS['Valles Centrales'])
    activo = _indice_ciudad(t, lista)
    piezas = []
    for i, n in enumerate(lista):
        on = ' hl-chip-on' if i == activo else ''
        piezas.append(
            f'<a class="hl-chip{on}" href="/seccion/?s={quote(n.lower())}">{esc(n)}</a>'
        )
    if activo is None:
        piezas.insert(0, f'<a class="hl-chip hl-chip-on" href="/">{esc(t["ciudad"])}</a>')
    return f"""<nav class="hl-barra" aria-label="Territorios">
  <div class="hl-barra-inner">
    <span class="hl-aqui">Estás en</span>
    {''.join(piezas)}
    <a class="hl-chip hl-chip-add" href="/contacto.html">+ Tu colonia</a>
    <span class="hl-region">Región {esc(ctx['region'])}</span>
  </div>
</nav>"""


def _reporta(t, ctx):
    return f"""<section class="hl-reporta">
  <div>
    <span class="kicker">Reporte vecinal</span>
    <h2>¿Qué pasa en tu calle?</h2>
    <p>Bache, fuga, poste caído, fiesta, balacera, perro perdido. Manda la foto y
    la publicamos con el nombre de tu colonia. Sin registro y sin costo.</p>
  </div>
  <div class="hl-reporta-acciones">
    <a class="hl-btn" href="/contacto.html">Mandar reporte</a>
    <a class="hl-btn hl-btn-linea" href="/seccion/?s=municipios">Ver reportes</a>
  </div>
</section>"""


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'hiperlocal')
