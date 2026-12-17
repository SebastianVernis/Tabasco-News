// Sitio atolinganoticias: assets estáticos + las funciones que antes corrían en Pages.
import { handleArticleRequest } from './article-middleware.js';

const API = 'https://zacatecas-cms.zacatecas-cms.workers.dev';

function limpio(request) {
  const h = new Headers(request.headers);
  h.delete('host');
  h.delete('cf-connecting-ip');
  h.delete('cf-ray');
  return h;
}

async function aCms(url, request) {
  const r = await fetch(url, { method: request.method, headers: limpio(request), redirect: 'manual' });
  const headers = new Headers(r.headers);
  headers.set('cache-control', 'public, max-age=300');
  return new Response(r.body, { status: r.status, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const p = url.pathname;
    const slug = env.SITE_SLUG;

    if (p === '/') return env.ASSETS.fetch(request);
    if (p.startsWith('/api/')) {
      const destino = new URL(API + p);
      destino.search = url.search;
      if (!destino.searchParams.get('site')) destino.searchParams.set('site', slug);
      return aCms(destino.toString(), request);
    }
    if (p === '/rss.xml' || p === '/feed.xml') return aCms(`${API}/api/rss/${slug}`, request);
    if (p === '/sitemap.xml') return aCms(`${API}/api/sitemap/${slug}`, request);
    if (p.startsWith('/articulo/')) {
      // /articulo/<slug> se convierte a /articulo/?slug=<slug> antes del
      // middleware: si no, no encuentra la nota y redirige a la portada.
      const m = p.match(/^\/articulo\/([^/]+)\/?$/);
      let req = request;
      if (m && !url.searchParams.get('slug')) {
        const destino = new URL(url);
        destino.searchParams.set('slug', decodeURIComponent(m[1]));
        req = new Request(destino, { method: request.method, headers: request.headers });
      }
      const next = () => env.ASSETS.fetch(new Request(new URL('/articulo/', url), request));
      return handleArticleRequest({ request: req, env, next }, slug);
    }
    return env.ASSETS.fetch(request);
  },
};
