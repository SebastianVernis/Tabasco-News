"""Arquetipo: Boletín comunitario.

La portada se arma como la hoja que se reparte en el mercado: primero los
módulos de servicio —agenda, trámites, teléfonos—, luego las notas, y al
costado la voz de los vecinos. Papel cálido, tarjetas redondeadas y escala
humana: titulares más chicos que en un periódico, mucho aire y ningún gesto
corporativo.

Los iconos se dibujan con CSS (bordes, clip-path, box-shadow). No hay
librerías, sprites ni fuentes de iconos.
"""
from html import escape as esc

import base as B

AGENDA = [
    ('Lun', '9:00', 'Tianguis de productores',
     'Frutas de temporada, quesillo y pan de horno en la explanada.'),
    ('Mié', '17:00', 'Reunión del comité de agua',
     'Salón ejidal. Se revisa el tandeo y las fugas de la semana.'),
    ('Jue', '18:30', 'Taller de lengua materna',
     'Casa de cultura. Abierto a niños y a quien quiera repasar.'),
    ('Sáb', '7:00', 'Faena del camino al río',
     'Traer herramienta. Se cierra con comida comunitaria.'),
    ('Dom', '11:00', 'Trueque y venta de artesanía',
     'Plaza principal, junto al kiosco.'),
]

SERVICIOS = [
    ('Agua potable', 'Presidencia municipal, de 9:00 a 15:00.'),
    ('Alumbrado', 'Reporta el número de poste y la calle.'),
    ('Recolección', 'Lunes, miércoles y viernes, desde las 6:00.'),
    ('Actas y trámites', 'Oficialía del Registro Civil, planta baja.'),
]

TELEFONOS = [
    ('Emergencias', '911'),
    ('Denuncia anónima', '089'),
    ('CFE, fallas de luz', '071'),
    ('Protección Civil', 'Ext. 102'),
]


def _agenda(t, ctx):
    filas = ''.join(
        f'<li><span class="cm-dia">{d} · {h}</span>'
        f'<div><strong>{esc(titulo)}</strong><span class="cm-nota">{esc(nota)}</span></div></li>'
        for d, h, titulo, nota in AGENDA
    )
    return f"""<article class="cm-mod cm-blk-agenda">
    <div class="cm-mod-head"><span class="ico ico-agenda" aria-hidden="true"></span>
      <h2>Agenda de la semana</h2></div>
    <p>Lo que se viene en {esc(t['ciudad'])} y sus alrededores.</p>
    <ul class="cm-lista">{filas}</ul>
    <a class="cm-liga" href="/contacto.html">Mandar un evento a la agenda</a>
  </article>"""


def _servicios(t, ctx):
    filas = ''.join(
        f'<div class="cm-servicio"><strong>{esc(k)}</strong><span>{esc(v)}</span></div>'
        for k, v in SERVICIOS
    )
    return f"""<article class="cm-mod cm-blk-servicios">
    <div class="cm-mod-head"><span class="ico ico-servicios" aria-hidden="true"></span>
      <h2>Servicios y trámites</h2></div>
    <p>Dónde se resuelve, sin dar vueltas.</p>
    <div class="cm-servicios-lista">{filas}</div>
    <a class="cm-liga" href="/seccion/?s=municipios">Notas de municipios</a>
  </article>"""


def _directorio(t, ctx):
    filas = ''.join(
        f'<div class="cm-tel"><span>{esc(k)}</span><b>{esc(v)}</b></div>' for k, v in TELEFONOS
    )
    return f"""<article class="cm-mod cm-blk-directorio">
    <div class="cm-mod-head"><span class="ico ico-alerta" aria-hidden="true"></span>
      <h2>De la comunidad</h2></div>
    <p>Números que conviene tener a mano.</p>
    <div class="cm-tel-lista">{filas}</div>
    <p class="cm-pie-nota">Protección Civil municipal atiende en la presidencia, de lunes a viernes.</p>
  </article>"""


def _avisa(t, ctx):
    return f"""<section class="cm-avisa">
    <span class="ico ico-avisa ico-grande" aria-hidden="true"></span>
    <div>
      <h2>Avisa a la redacción</h2>
      <p>¿Se cayó un árbol, falta el agua, hay una fiesta o un pleito? Mándanos texto,
      foto o audio. Los avisos de la comunidad se publican sin costo y con tu nombre,
      si así lo quieres.</p>
    </div>
    <div class="cm-botones">
      <a class="cm-btn" href="/contacto.html">Mandar mensaje</a>
      <a class="cm-btn cm-btn-ghost" href="/acerca-de.html">Cómo colaborar</a>
    </div>
  </section>"""


def _vecinos(t, ctx):
    return f"""<aside class="cm-vecinos">
    <div class="cm-mod-head"><span class="ico ico-vecinos" aria-hidden="true"></span>
      <h2>Vecinos</h2></div>
    <p>Lo que se dice en el mercado, en la asamblea y en la fila del agua.</p>
    <div class="cm-voces" data-slot="vecinos" data-kind="quote" data-n="2"></div>
    <a class="cm-liga" href="/seccion/?s=opinión">Mandar tu opinión</a>
  </aside>"""


def _apertura(t, ctx):
    """La apertura es la de las variantes; sólo se le pone voz de boletín."""
    portada = t['variantes']['portada']
    h1 = ''
    if portada == 'titulares-numerados':
        # esa variante no trae h1; el boletín sí necesita un encabezado de página
        h1 = f'<h1 class="solo-lector">{esc(t["nombre"])}: noticias de {esc(ctx["region"])}</h1>'
    return h1 + B.hero(portada, t)


def home(t, ctx, m):
    """Estructura de portada a cargo de layouts.py; el arquetipo aporta el tono."""
    import layouts as L
    return L.componer(t, ctx, m, 'comunitario')
