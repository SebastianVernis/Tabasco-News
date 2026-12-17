import { Hono } from 'hono'
import { SITES_CONFIG } from '../config.js'

const app = new Hono()

const esc = (s) =>
  String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

// Normaliza un dominio a un origen absoluto con un solo esquema.
// SITIOS.DOMINIO ya trae el esquema en la mayoría de los registros
// ("https://sitio.pages.dev") y en algunos viene desnudo ("sitio.pages.dev"),
// así que hay que aceptar ambos sin producir "https://https://...".
const normalizeOrigin = (value, fallback) => {
  const raw = String(value || '').trim()
  if (!raw) return fallback
  const scheme = /^http:\/\//i.test(raw) ? 'http' : 'https'
  // Colapsa esquemas repetidos (datos ya corruptos: https://https://host)
  const host = raw.replace(/^(?:https?:\/\/)+/i, '').replace(/\/+$/, '')
  return host ? `${scheme}://${host}` : fallback
}

// Memo por isolate: ¿existe ARTICULOS_CMS.FOCUS_KEYWORD? (null = aún sin probar)
let cmsHasKeywordColumn = null

// Consulta tolerante: si una tabla/columna no existe en esta D1 (p. ej. la
// migración SEO con FOCUS_KEYWORD), no se pierde el resto del sitemap.
const safeQuery = async (db, label, siteSlug, sql) => {
  try {
    const res = await db.prepare(sql).bind(`%${siteSlug}%`).all()
    return res.results || []
  } catch (err) {
    console.error('[sitemap] query error:', label, siteSlug, err && err.message)
    return []
  }
}

app.get('/:site', async (c) => {
  const siteSlug = c.req.param('site').toLowerCase()
  const db = c.env.DB
  const now = new Date()
  const twoDaysAgo = new Date(now - 2 * 24 * 60 * 60 * 1000)

  // Obtener nombre y dominio del sitio desde la tabla SITIOS si existe
  let siteName = siteSlug
  let siteOrigin = `https://${siteSlug}.tabasco-cms.workers.dev`
  try {
    const siteRow = await db.prepare(
      'SELECT NOMBRE, DOMINIO FROM SITIOS WHERE SLUG = ? LIMIT 1'
    ).bind(siteSlug).first()
    if (siteRow?.NOMBRE) siteName = siteRow.NOMBRE
    // DOMINIO puede venir con o sin esquema: normalizar para no duplicar https://
    if (siteRow?.DOMINIO) siteOrigin = normalizeOrigin(siteRow.DOMINIO, siteOrigin)
  } catch (err) {
    console.error('[sitemap] sitios lookup error:', siteSlug, err && err.message)
  }

  // SITIOS.DOMINIO apunta hoy al dominio real del sitio.
  // Si por alguna razón no resuelve, usar el fallback de workers.dev.
  if (!siteOrigin || /^https?:\/\/[^/]*\.(pages|workers)\.dev$/i.test(siteOrigin)) {
    const cfgDomain = SITES_CONFIG[siteSlug]?.dominio
    siteOrigin = normalizeOrigin(cfgDomain, `https://${siteSlug}.tabasco-cms.workers.dev`)
  }

  const cmsSql = `SELECT SLUG, TITULO, FECHA_PUBLICACION, FOCUS_KEYWORD, CATEGORIA
         FROM ARTICULOS_CMS
         WHERE ESTADO = 'PUBLICADO' AND SITIOS_DESTINO LIKE ?
         ORDER BY FECHA_PUBLICACION DESC LIMIT 1000`

  // Fallback para D1 sin la migración SEO (ARTICULOS_CMS.FOCUS_KEYWORD ausente)
  const cmsSqlNoKeyword = `SELECT SLUG, TITULO, FECHA_PUBLICACION, NULL AS FOCUS_KEYWORD, CATEGORIA
         FROM ARTICULOS_CMS
         WHERE ESTADO = 'PUBLICADO' AND SITIOS_DESTINO LIKE ?
         ORDER BY FECHA_PUBLICACION DESC LIMIT 1000`

  let cmsRows = []
  if (cmsHasKeywordColumn !== false) {
    try {
      const res = await db.prepare(cmsSql).bind(`%${siteSlug}%`).all()
      cmsHasKeywordColumn = true
      cmsRows = res.results || []
    } catch (err) {
      // La columna no existe en esta D1: recordarlo para el resto del isolate
      cmsHasKeywordColumn = false
      console.error('[sitemap] ARTICULOS_CMS sin FOCUS_KEYWORD:', siteSlug, err && err.message)
    }
  }
  if (cmsHasKeywordColumn === false) {
    cmsRows = await safeQuery(db, 'ARTICULOS_CMS(no-keyword)', siteSlug, cmsSqlNoKeyword)
  }

  const paraSql = `SELECT SLUG, TITULO_PARAFRASEADO AS TITULO, FECHA_PUBLICACION,
                NULL AS FOCUS_KEYWORD, CATEGORIA
         FROM ARTICULOS_PARAFRASEADOS
         WHERE ESTADO = 'PUBLICADO' AND SITIO_DESTINO LIKE ? AND SLUG IS NOT NULL
         ORDER BY FECHA_PUBLICACION DESC LIMIT 1000`

  const paraRows = await safeQuery(db, 'ARTICULOS_PARAFRASEADOS', siteSlug, paraSql)

  const seen = new Set()
  const articles = [...cmsRows, ...paraRows]
    .filter((a) => {
      if (!a.SLUG || seen.has(a.SLUG)) return false
      seen.add(a.SLUG)
      return true
    })
    .sort((a, b) => new Date(b.FECHA_PUBLICACION || 0) - new Date(a.FECHA_PUBLICACION || 0))

  let xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
  <url>
    <loc>${esc(siteOrigin)}/</loc>
    <lastmod>${now.toISOString().slice(0, 10)}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>1.0</priority>
  </url>\n`

  for (const a of articles) {
    const pubDate = a.FECHA_PUBLICACION ? new Date(a.FECHA_PUBLICACION) : null
    const isoDate = (pubDate || now).toISOString()
    const isRecent = pubDate && pubDate >= twoDaysAgo
    const title = esc(a.TITULO)
    const keywords = esc(a.FOCUS_KEYWORD || a.CATEGORIA || '')

    xml += `  <url>
    <loc>${esc(siteOrigin)}/articulo/${a.SLUG}</loc>
    <lastmod>${isoDate.slice(0, 10)}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>\n`

    if (isRecent && title) {
      xml += `    <news:news>
      <news:publication>
        <news:name>${esc(siteName)}</news:name>
        <news:language>es</news:language>
      </news:publication>
      <news:publication_date>${isoDate}</news:publication_date>
      <news:title>${title}</news:title>${keywords ? `\n      <news:keywords>${keywords}</news:keywords>` : ''}
    </news:news>\n`
    }

    xml += `  </url>\n`
  }

  xml += `</urlset>`

  return c.text(xml, 200, {
    'Content-Type': 'application/xml; charset=utf-8',
    'Cache-Control': 'public, max-age=3600',
  })
})

export default app
