# Red Zacatecas — 50 sitios, un CMS, una D1

Red de noticias locales para Zacatecas. Los 50 sitios viven en **un solo CMS**,
con **una sola base D1** y una **cuenta de Cloudflare independiente**.

## Estado actual

| Pieza | Dónde |
|---|---|
| CMS | `https://zacatecas-cms.zacatecasmx.workers.dev` (`/api/health`) |
| D1 | `news_db_zacatecas` · por provisionar |
| KV | `ARTICLES_KV_ZACATECAS` · por provisionar |
| Cuenta | por provisionar (token en `.env`) |
| Sitios | `https://<slug>.zacatecasmx.workers.dev` (50) |
| Panel | `https://zacatecas-cms.zacatecasmx.workers.dev/admin/` |
| R2 | `zacatecas-news-uploads` |

Los sitios van como **Workers con assets**, no como proyectos de Pages: Pages
topa en 20 proyectos por cuenta y la red necesita 50. El tope de scripts de
Workers es 100, así que 51 caben sin problema.

## Números

- 50 identidades editoriales, 50 firmas únicas (arquetipo + paleta + tipografía +
  cabecera + navegación + portada + tarjetas): 12 arquetipos, 7 zonas
  (Centro, Norte, Sur, Oriente, Poniente, Sierra, Conurbano).
- Cada sitio: cabecera, navegación, ticker, portada, nota, sección y cuatro
  páginas fijas (`acerca-de`, `contacto`, `privacidad`, `terminos`).
- D1: maestra + `ARTICULOS_CMS` + `SITIOS` + `USUARIOS` + `FB_TIMERS` + 50 tablas
  `ARTICULOS_SITIO_*`.

## Regenerar

```bash
cd ~/projects/Zacatecas-News
python3 scripts/diseno/tokens.py          # 50 identidades
python3 scripts/preparar_sitios.py        # esqueleto + legales
python3 scripts/diseno/render.py --todos  # portada, nota, sección, CSS, JS
python3 scripts/marcas.py                # emblemas y og.jpg
python3 scripts/generar_d1.py             # migración + seed + config.js
python3 scripts/generar_workers.py        # _worker.js + wrangler.toml por sitio
```

## Desplegar

La cuenta nueva y sus recursos (D1, KV, R2, Worker, subdominio) se crean con:

```bash
export CLOUDFLARE_API_TOKEN="$(grep '^CF_API_KEY=' .env | cut -d= -f2-)"
./deploy_zacatecas.sh --plan     # valida y muestra lo que haría
./deploy_zacatecas.sh --infra    # D1 + KV + R2 + worker del CMS
./deploy_zacatecas.sh --sitios   # 50 sitios como Workers con assets
./deploy_zacatecas.sh --health   # comprobación en producción
```

Cada sitio es un Worker con `[assets] directory = "."`, `run_worker_first = true`
y la bandera `global_fetch_strictly_public` (sin ella, el `fetch` al CMS desde
otro Worker del mismo workers.dev devuelve `error code: 1042`). El handler
conserva lo que hacían las Pages Functions: proxy `/api/*`, `/rss.xml`,
`/sitemap.xml` y las etiquetas OG de la nota consultando D1.

## Ingesta n8n

`workflows/zacatecas-ingesta.json` es la cadena de ingesta (fuentes → limpieza →
paráfrasis → reparto → `POST /api/articles/bulk`). Falta cargarla en n8n y
asignarle credenciales cuando la cuenta y el CMS estén arriba.

## Pendientes

- Crear la cuenta de Cloudflare y el subdominio `zacatecasmx`.
- Habilitar R2 en el panel y activar el host público del bucket.
- Sustituir las fuentes RSS heredadas por fuentes de Zacatecas verificadas.
- Dominios propios: hoy todo vive en `<slug>.zacatecasmx.workers.dev`.
- Redes sociales: columnas `FACEBOOK_*` vacías; publisher sin tocar.
