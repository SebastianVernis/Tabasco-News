// Generado por scripts/fixes/fix-rss-sitemap-2026-11-18.py
// rss.xml.js — Feed RSS 2.0 del sitio (Buffer / lectores RSS)
// Proxy a https://zacatecas-cms.zacatecas-cms.workers.dev/api/rss/atolinganoticias: el contenido lo genera el worker CMS (1), este
// archivo solo lo publica en el dominio del sitio con el content-type correcto.

const WORKER_BASE = 'https://zacatecas-cms.zacatecas-cms.workers.dev'
const SITE_SLUG = 'atolinganoticias'
const UPSTREAM = `${WORKER_BASE}/api/rss/atolinganoticias`
const CONTENT_TYPE = 'application/rss+xml; charset=utf-8'

async function proxy(upstream, method) {
  let res
  try {
    res = await fetch(upstream, {
      headers: {
        Accept: 'application/rss+xml, application/xml;q=0.9, */*;q=0.8',
        'User-Agent': 'oaxaca-news-pages-proxy',
      },
      cf: { cacheTtl: 0 },
    })
  } catch (err) {
    // El worker no respondió (DNS, timeout, 5xx de red)
    return new Response(`upstream fetch failed: ${err.message}`, {
      status: 502,
      headers: {
        'Content-Type': 'text/plain; charset=utf-8',
        'Cache-Control': 'no-store',
      },
    })
  }

  const body = await res.text()

  // Passthrough del error con el status real del worker (404 slug inexistente, 500, etc.)
  if (!res.ok) {
    return new Response(method === 'HEAD' ? null : body, {
      status: res.status,
      headers: {
        'Content-Type': res.headers.get('Content-Type') || 'text/plain; charset=utf-8',
        'Cache-Control': 'no-store',
      },
    })
  }

  return new Response(method === 'HEAD' ? null : body, {
    status: 200,
    headers: {
      'Content-Type': CONTENT_TYPE,
      'Cache-Control': 'public, max-age=600',
      'X-Upstream': upstream,
    },
  })
}

export async function onRequest(context) {
  const method = context.request.method.toUpperCase()
  if (method !== 'GET' && method !== 'HEAD') {
    return new Response('Method Not Allowed', {
      status: 405,
      headers: { Allow: 'GET, HEAD' },
    })
  }
  return proxy(UPSTREAM, method)
}
