// src/routes/rss.js — Feeds RSS 2.0 por sitio y global
//
// El feed se publica en el propio sitio vía functions/rss.xml.js, que hace proxy
// a /api/rss/:site. Por eso las URLs internas deben ser las canónicas del sitio
// (pages.dev), no los dominios previstos que aún no existen en DNS.

import { Hono } from 'hono';
import { parseArticleRow } from '../utils/helpers.js';
import { SITES_CONFIG } from '../config.js';

const rss = new Hono();

// ── Helpers RSS ───────────────────────────────────────────────

const xmlEsc = (str) => {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
};

const toRFC822 = (dateStr) => {
  const d = dateStr ? new Date(dateStr) : new Date();
  return isNaN(d.getTime()) ? new Date().toUTCString() : d.toUTCString();
};

// Un origen válido: un solo esquema, sin barra final.
const normalizeOrigin = (value, fallback) => {
  const raw = String(value || '').trim();
  if (!raw) return fallback;
  const scheme = /^http:\/\//i.test(raw) ? 'http' : 'https';
  const host = raw.replace(/^(?:https?:\/\/)+/i, '').replace(/\/+$/, '');
  return host ? `${scheme}://${host}` : fallback;
};

// El subdominio real de Pages no siempre coincide con el nombre del proyecto.
const PAGES_SUBDOMAIN_OVERRIDES = {
  hoyvallescentrales: 'hoyvallescentrales-5ix.pages.dev',
};

const workersOrigin = (slug) =>
  `https://${PAGES_SUBDOMAIN_OVERRIDES[slug] || `${slug}.tabasco-cms.workers.dev`}`;

// Nombre y origen del sitio: SITIOS (D1) manda; config.js es el respaldo.
const siteMeta = async (db, slug) => {
  const cfg = SITES_CONFIG[slug] || {};
  let nombre = cfg.nombre || slug;
  let origin = workersOrigin(slug);
  try {
    const row = await db
      .prepare('SELECT NOMBRE, DOMINIO FROM SITIOS WHERE SLUG = ? LIMIT 1')
      .bind(slug)
      .first();
    if (row?.NOMBRE) nombre = row.NOMBRE;
    const dom = String(row?.DOMINIO || '');
    // Se usa el dominio de SITIOS si es un dominio conocido (workers.dev o pages.dev);
    // los dominios previstos (.click, .lat…) todavía no resuelven.
    if (/\.(workers|pages)\.dev\/?$/i.test(dom)) origin = normalizeOrigin(dom, origin);
  } catch (_) {}
  return { nombre, origin };
};

const buildRSSXml = (articles, meta, feedUrl) => {
  const lastBuild = articles.length > 0
    ? toRFC822(articles[0].publishedAt)
    : new Date().toUTCString();

  const items = articles.map((a) => {
    const slug = a.slug || '';
    const articleUrl = `${meta.origin}/articulo/${encodeURIComponent(slug)}`;
    const imageUrl = a.imageUrl && String(a.imageUrl).startsWith('http') ? a.imageUrl : null;
    const enclosure = imageUrl
      ? `\n    <enclosure url="${xmlEsc(imageUrl)}" type="image/jpeg" length="0"/>`
      : '';

    return `
  <item>
    <title>${xmlEsc(a.title)}</title>
    <link>${xmlEsc(articleUrl)}</link>
    <guid isPermaLink="true">${xmlEsc(articleUrl)}</guid>
    <description>${xmlEsc(a.excerpt || a.title)}</description>
    <pubDate>${toRFC822(a.publishedAt)}</pubDate>
    ${a.category ? `<category>${xmlEsc(a.category)}</category>\n    ` : ''}${enclosure}
  </item>`;
  }).join('');

  return `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${xmlEsc(meta.nombre)}</title>
    <description>${xmlEsc(meta.nombre)} — noticias de Oaxaca</description>
    <link>${xmlEsc(meta.origin)}/</link>
    <atom:link href="${xmlEsc(feedUrl)}" rel="self" type="application/rss+xml"/>
    <lastBuildDate>${lastBuild}</lastBuildDate>
    <language>es-MX</language>
    <ttl>60</ttl>${items}
  </channel>
</rss>`;
};

// Obtiene artículos publicados del sitio. Cada tabla se consulta por separado:
// si una no existe en esta D1, la otra sigue alimentando el feed.
const fetchRSSArticles = async (db, siteSlug, limit = 20) => {
  const s = siteSlug ? `%${siteSlug}%` : '%';
  const queries = [
    `SELECT ID, TITULO_PARAFRASEADO as TITULO, SLUG, DESCRIPCION_PARAFRASEADA as DESCRIPCION,
            FECHA_PUBLICACION, URL_IMAGEN, CATEGORIA, SITIO_DESTINO
       FROM ARTICULOS_PARAFRASEADOS
      WHERE ESTADO = 'PUBLICADO' AND SITIO_DESTINO LIKE ?
      ORDER BY FECHA_PUBLICACION DESC LIMIT ?`,
    `SELECT ID, TITULO, SLUG, DESCRIPCION, FECHA_PUBLICACION, URL_IMAGEN, CATEGORIA, SITIOS_DESTINO
       FROM ARTICULOS_CMS
      WHERE ESTADO = 'PUBLICADO' AND SITIOS_DESTINO LIKE ?
      ORDER BY FECHA_PUBLICACION DESC LIMIT ?`,
  ];

  const rows = [];
  for (const sql of queries) {
    try {
      const res = await db.prepare(sql).bind(s, limit).all();
      rows.push(...(res.results || []));
    } catch (err) {
      console.error('[rss] query error:', siteSlug, err && err.message);
    }
  }

  const seen = new Set();
  return rows
    .map(parseArticleRow)
    .filter((a) => {
      if (!a || !a.slug || seen.has(a.slug)) return false;
      seen.add(a.slug);
      return true;
    })
    .sort((a, b) => new Date(b.publishedAt) - new Date(a.publishedAt))
    .slice(0, limit);
};

// ── GET /rss/:site — Feed RSS de un sitio específico ─────────
rss.get('/:site', async (c) => {
  const siteSlug = c.req.param('site').toLowerCase().trim();
  if (!/^[a-z0-9-]+$/.test(siteSlug)) return c.text('404', 404);
  if (!SITES_CONFIG[siteSlug]) return c.text('404', 404);

  const meta = await siteMeta(c.env.DB, siteSlug);
  const feedUrl = `${meta.origin}/rss.xml`;

  const kvKey = `rss:v2:${siteSlug}`;
  try {
    const cached = await c.env.ARTICLES_KV?.get(kvKey);
    if (cached) {
      return new Response(cached, {
        headers: { 'Content-Type': 'application/rss+xml; charset=utf-8', 'Cache-Control': 'public, max-age=600' },
      });
    }
  } catch (_) {}

  const articles = await fetchRSSArticles(c.env.DB, siteSlug, 20);
  const xml = buildRSSXml(articles, meta, feedUrl);

  try {
    await c.env.ARTICLES_KV?.put(kvKey, xml, { expirationTtl: 1800 });
  } catch (_) {}

  return new Response(xml, {
    headers: {
      'Content-Type': 'application/rss+xml; charset=utf-8',
      'Cache-Control': 'public, max-age=600',
    },
  });
});

// ── GET /rss — Feed global (todos los sitios) ────────────────
rss.get('/', async (c) => {
  const articles = await fetchRSSArticles(c.env.DB, null, 30);
  const xml = buildRSSXml(
    articles,
    { nombre: 'NexoPress Tabasco', origin: 'https://tabasco-cms.tabasco-cms.workers.dev' },
    'https://tabasco-cms.tabasco-cms.workers.dev/api/rss'
  );
  return new Response(xml, {
    headers: { 'Content-Type': 'application/rss+xml; charset=utf-8', 'Cache-Control': 'public, max-age=600' },
  });
});

export default rss;
