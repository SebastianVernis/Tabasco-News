import { handleArticleRequest } from '../../_shared/article-middleware.js';

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const { pathname } = url;

  if (!pathname.startsWith('/articulo')) {
    return await context.next();
  }

  // Skip static files (images, css, js, fonts) — let Pages serve them directly.
  if (/\.(css|js|json|png|jpg|jpeg|gif|svg|webp|ico|woff|woff2|ttf|eot)$/i.test(pathname)) {
    return await context.next();
  }

  // Ruta limpia /articulo/<slug> → ?slug=<slug> (el router del sitio usa query).
  if (!url.searchParams.get('slug')) {
    const m = pathname.match(/^\/articulo\/([^/]+)\/?$/);
    if (m) {
      const destino = new URL(url);
      destino.searchParams.set('slug', decodeURIComponent(m[1]));
      const req = new Request(destino, { method: context.request.method, headers: context.request.headers });
      return handleArticleRequest({ ...context, request: req }, 'atolinganoticias');
    }
  }

  return handleArticleRequest(context, 'atolinganoticias');
}
