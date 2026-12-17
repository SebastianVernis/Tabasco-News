#!/usr/bin/env python3
"""Prepara el esqueleto de los 50 sitios de Tabasco: copia la plantilla de
Pages (functions, _routes, _redirects, robots, manifest), la reescribe para
cada slug y genera las cuatro paginas fijas con la identidad del sitio.

Uso: python3 scripts/preparar_sitios.py [--site slug]
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
DIS = BASE / 'scripts' / 'diseno'
PLANTILLA = BASE / '_plantilla'
CMS = BASE / 'tabasco-cms'
API = 'https://tabasco-cms.tabasco-cms.workers.dev'
sys.path.insert(0, str(DIS))
import base as B  # noqa: E402

FECHA_LEGAL = 'noviembre de 2026'


def ctx_de(t):
    return {'lema': t['lema'], 'ciudad': t['ciudad'], 'firma': t['firma'],
            'secciones': t['secciones'], 'region': t['region']}


def marco(t, ctx, nombre, cuerpo):
    return f"""{B.head(t, ctx, titulo=f'{nombre} — {t["nombre"]}')}
<body data-medio="{t['nombre']}" data-api="{API}" data-site="{t['slug']}">
{B.cabecera(t, ctx)}
{B.navegacion(t, ctx)}
{B.ticker(t, ctx)}
<main class="wrap fija">
  <article class="fija-prosa">
    <span class="kicker">{t['region']}</span>
    <h1>{nombre}</h1>
    {cuerpo}
  </article>
</main>
{B.pie(t, ctx)}
{B.scripts()}
</body>
</html>
"""


def acerca(t, ctx):
    cuerpo = f"""
<p><strong>{t['nombre']}</strong> es un medio digital con sede en {t['ciudad']}, Tabasco, dedicado a la información de la zona {t['region']}. Publicamos notas de servicio, política local, seguridad, economía, deportes y cultura con un principio simple: lo que le pasa a la zona se cuenta desde la zona.</p>
<h2>Qué cubrimos</h2>
<p>Nuestra cobertura se concentra en {t['ciudad']} y su área metropolitana: colonias, comisarías, cabildo, obra pública, servicios, movilidad, precios y vida cotidiana. Cuando una nota de Tabasco o del país afecta directamente a nuestros lectores, la traemos y la explicamos.</p>
<h2>Cómo trabajamos</h2>
<p>Verificamos antes de publicar: contrastamos la fuente original, revisamos documentos y buscamos una segunda confirmación cuando la información es delicada. Distinguimos la noticia del comentario y señalamos con claridad cuándo un contenido es opinión.</p>
<h2>Correcciones</h2>
<p>Si publicamos un dato equivocado lo corregimos en la misma nota y lo hacemos notar. Cualquier lector puede pedir una corrección escribiendo a <a href="mailto:{t['contacto']}">{t['contacto']}</a> con el enlace de la nota y el dato que considera incorrecto.</p>
<h2>Transparencia</h2>
<p>La publicidad, cuando exista, se identifica como tal. Ningún anunciante revisa ni aprueba contenidos informativos. Los ingresos del medio no condicionan la línea editorial.</p>
<h2>Contacto</h2>
<p>Correo: <a href="mailto:{t['contacto']}">{t['contacto']}</a><br>Horario de atención: lunes a viernes, 9:00 a 18:00 (centro de México).</p>
<p class="last-updated">Última actualización: {FECHA_LEGAL}.</p>
"""
    return marco(t, ctx, 'Quiénes somos', cuerpo)


def contacto(t, ctx):
    cuerpo = f"""
<p>Para enviar información, solicitar una corrección, pedir una entrevista o proponer una colaboración, escríbenos. Leemos todos los mensajes y respondemos en horario laboral.</p>
<h2>Correo electrónico</h2>
<p><a href="mailto:{t['contacto']}">{t['contacto']}</a></p>
<h2>Redacción</h2>
<p>{t['firma']}<br>{t['ciudad']}, Tabasco, México</p>
<h2>Horario de atención</h2>
<p>Lunes a viernes: 9:00 a 18:00 (centro de México).<br>Sábados: 9:00 a 13:00.</p>
<h2>Denuncias y filtraciones</h2>
<p>Si la información es sensible, indícalo en el asunto del correo. Podemos acordar un canal alterno y proteger la identidad de la fuente; no publicamos nombres de personas que pidan reserva.</p>
<h2>Publicidad</h2>
<p>Para tarifas y disponibilidad de espacios, escribe al mismo correo con el asunto «Publicidad».</p>
<p class="last-updated">Última actualización: {FECHA_LEGAL}.</p>
"""
    return marco(t, ctx, 'Contacto', cuerpo)


def privacidad(t, ctx):
    cuerpo = f"""
<p><strong>{t['nombre']}</strong> (en adelante, «el medio»), con domicilio en {t['ciudad']}, Tabasco, México, y sitio <a href="https://{t['dominio']}">https://{t['dominio']}</a>, es responsable del tratamiento de los datos personales que recaba, en términos de la Ley Federal de Protección de Datos Personales en Posesión de los Particulares.</p>
<h2>Datos que recabamos</h2>
<ul>
<li>Correo electrónico, cuando el lector se suscribe voluntariamente a un boletín.</li>
<li>Mensajes y datos que el lector envía por correo para contacto, correcciones o denuncias.</li>
<li>Datos técnicos agregados de navegación: páginas vistas, tipo de dispositivo, navegador y país, sin identificar personas.</li>
</ul>
<h2>Para qué los usamos</h2>
<ul>
<li>Enviar el boletín y avisos del medio, si el lector lo autorizó.</li>
<li>Atender solicitudes, correcciones y denuncias.</li>
<li>Medir el desempeño del sitio y mejorar su funcionamiento.</li>
</ul>
<h2>Transferencias y encargados</h2>
<p>El sitio se aloja en Cloudflare, que procesa solicitudes técnicas como proveedor de infraestructura. No vendemos, rentamos ni compartimos datos personales con terceros para fines publicitarios. Cuando la ley lo exija, los pondremos a disposición de la autoridad competente.</p>
<h2>Cookies</h2>
<p>Usamos cookies técnicas y almacenamiento local necesarios para recordar preferencias de lectura. No usamos cookies de perfilamiento publicitario. El lector puede borrarlas desde la configuración de su navegador; algunas funciones pueden dejar de operar.</p>
<h2>Derechos ARCO</h2>
<p>El titular puede solicitar acceso, rectificación, cancelación u oposición al tratamiento de sus datos escribiendo a <a href="mailto:{t['contacto']}">{t['contacto']}</a>. La solicitud debe incluir nombre, medio de contacto y la petición concreta. Responderemos en un plazo máximo de veinte días hábiles.</p>
<h2>Conservación</h2>
<p>Los correos de suscripción se conservan mientras la suscripción esté activa. Los mensajes de contacto se conservan el tiempo necesario para atender la solicitud y, después, se eliminan.</p>
<h2>Cambios a este aviso</h2>
<p>Cualquier cambio sustancial se publicará en esta misma página con su fecha de actualización.</p>
<p class="last-updated">Última actualización: {FECHA_LEGAL}.</p>
"""
    return marco(t, ctx, 'Aviso de privacidad', cuerpo)


def terminos(t, ctx):
    cuerpo = f"""
<p>El acceso y uso de <a href="https://{t['dominio']}">https://{t['dominio']}</a> implica aceptar estos términos. Si el lector no está de acuerdo, debe abstenerse de usar el sitio.</p>
<h2>Naturaleza del contenido</h2>
<p>{t['nombre']} publica información periodística de la zona {t['region']} y de interés general. El contenido es informativo y no constituye asesoría legal, financiera, médica ni de inversión. Las cifras de mercado que puedan aparecer en el cintillo provienen de fuentes públicas y se muestran con fines ilustrativos.</p>
<h2>Propiedad intelectual</h2>
<p>Los textos, titulares, fotografías, gráficos y el diseño del sitio son propiedad del medio o se usan con autorización. Se permite citar fragmentos con atribución y enlace a la nota original. No se autoriza la reproducción íntegra ni el uso comercial sin permiso escrito.</p>
<h2>Uso permitido</h2>
<p>El lector se compromete a no interferir con el funcionamiento del sitio, no intentar acceder a áreas restringidas y no automatizar la extracción masiva de contenidos sin autorización.</p>
<h2>Comentarios y aportaciones</h2>
<p>Cuando el sitio habilite comentarios o envíos de lectores, el medio podrá moderar, editar por extensión o retirar contenidos que sean difamatorios, discriminatorios, ilegales o ajenos al tema.</p>
<h2>Enlaces de terceros</h2>
<p>El sitio puede enlazar a páginas externas. El medio no controla ni responde por sus contenidos, políticas o disponibilidad.</p>
<h2>Publicidad</h2>
<p>Los espacios publicitarios se identifican como tales. La responsabilidad por las afirmaciones de un anunciante corresponde al anunciante.</p>
<h2>Limitación de responsabilidad</h2>
<p>El medio procura que la información sea exacta y oportuna, pero no garantiza la ausencia de errores. Las decisiones que el lector tome con base en el contenido son de su responsabilidad. Cuando se detecte un error, se corregirá conforme a la política descrita en «Quiénes somos».</p>
<h2>Legislación aplicable</h2>
<p>Estos términos se rigen por las leyes de los Estados Unidos Mexicanos y, en lo que corresponda, por la legislación del estado de Tabasco. Las controversias se someterán a los tribunales competentes de {t['ciudad']}, Tabasco.</p>
<p class="last-updated">Última actualización: {FECHA_LEGAL}.</p>
"""
    return marco(t, ctx, 'Términos de uso', cuerpo)


PAGINAS = {'acerca-de.html': acerca, 'contacto.html': contacto,
           'privacidad.html': privacidad, 'terminos.html': terminos}


def reescribir(ruta, cambios):
    txt = ruta.read_text(encoding='utf-8')
    for viejo, nuevo in cambios:
        txt = txt.replace(viejo, nuevo)
    ruta.write_text(txt, encoding='utf-8')


def preparar(t):
    slug = t['slug']
    d = CMS / 'sites' / slug
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(PLANTILLA, d)

    reescribir(d / 'functions' / '_middleware.js', [("'aldiamixteca'", f"'{slug}'")])
    reescribir(d / 'functions' / 'articulo' / '[slug].js', [("'aldiamixteca'", f"'{slug}'")])
    reescribir(d / 'functions' / 'api.js', [
        ('https://tabasco-cms.tabasco-cms.workers.dev', API),
    ])
    for f in ('rss.xml.js', 'sitemap.xml.js'):
        reescribir(d / 'functions' / f, [
            ('https://tabasco-cms.tabasco-cms.workers.dev', API),
            ("'aldiamixteca'", f"'{slug}'"),
            ('aldiamixteca', slug),
        ])
    (d / 'robots.txt').write_text(
        'User-agent: *\nAllow: /\nDisallow: /api/\n'
        f'Sitemap: https://{t["dominio"]}/sitemap.xml\n', encoding='utf-8')
    (d / 'wrangler.toml').write_text(
        f'name = "{slug}"\n'
        'pages_build_output_dir = "."\n'
        'compatibility_date = "2024-01-01"\n\n'
        '[[d1_databases]]\n'
        'binding = "DB"\n'
        'database_name = "news_db_tabasco"\n'
        'database_id = "REEMPLAZA_ID_D1"\n', encoding='utf-8')
    (d / 'manifest.json').write_text(json.dumps({
        'name': t['nombre'],
        'short_name': t['nombre'],
        'description': f'Noticias de la zona {t["region"]}, {t["ciudad"]}, Tabasco',
        'start_url': '/', 'scope': '/', 'display': 'standalone',
        'background_color': t['paleta']['bg'], 'theme_color': t['paleta']['accent'],
        'lang': 'es-MX',
        'icons': [
            {'src': 'favicon-32x32.png', 'sizes': '32x32', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'logo-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'logo-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'maskable-icon.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        ],
    }, ensure_ascii=False, indent=2), encoding='utf-8')

    ctx = ctx_de(t)
    for archivo, fn in PAGINAS.items():
        (d / archivo).write_text(fn(t, ctx), encoding='utf-8')
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site')
    a = ap.parse_args()
    ids = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
    if a.site:
        ids = [i for i in ids if i['slug'] == a.site]
    for t in ids:
        d = preparar(t)
        print(f"{t['slug']:<26} {len(list(d.rglob('*')))} archivos")


if __name__ == '__main__':
    main()
