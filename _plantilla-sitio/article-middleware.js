async function resolveArticleBySlug(db, slug) {
  // Algunas bases (p. ej. zacatecas-cms) no tienen LEGACY_SLUG; si la consulta
  // truena por esa columna, se reintenta sin ella en vez de rendirse.
  const para = (legacy) => `SELECT ID as para_id, SLUG as canonical_slug, ${legacy ? "LEGACY_SLUG" : "NULL"} as legacy_slug, TITULO_PARAFRASEADO as title, DESCRIPCION_PARAFRASEADA as desc, URL_IMAGEN as image FROM ARTICULOS_PARAFRASEADOS`;
  const cms = (legacy) => `SELECT ID as para_id, SLUG as canonical_slug, ${legacy ? "LEGACY_SLUG" : "NULL"} as legacy_slug, TITULO as title, DESCRIPCION as desc, URL_IMAGEN as image FROM ARTICULOS_CMS`;

  const intentos = [
    [para(true), "SLUG", false],
    [para(false), "SLUG", false],
    [cms(true), "SLUG", true],
    [cms(false), "SLUG", true],
    [para(true), "LEGACY_SLUG", false],
    [para(false), "LEGACY_SLUG", false],
    [cms(true), "LEGACY_SLUG", true],
    [cms(false), "LEGACY_SLUG", true],
  ];

  for (const [sql, campo, esCMS] of intentos) {
    try {
      const article = await db.prepare(`${sql} WHERE ${campo} = ? AND ESTADO = 'PUBLICADO' LIMIT 1`).bind(slug).first();
      if (article) return { article, isCMS: esCMS };
    } catch (_) {
      // columna inexistente o base distinta: probar la siguiente variante
    }
  }
  return { article: null, isCMS: false };
}

export async function handleArticleRequest(context, siteSlug) {
  const { request, env, next } = context;
  const url = new URL(request.url);
  
  // Skip non-HTML requests (CSS, JS, images, etc.)
  const pathname = url.pathname;
  if (/\.(css|js|json|png|jpg|jpeg|gif|svg|webp|ico|woff|woff2|ttf|eot)$/i.test(pathname)) {
    return await next();
  }
  
  const requestedSlug = url.searchParams.get('slug');
  const canonicalUrl = `${url.origin}/articulo/${encodeURIComponent(requestedSlug)}`;

  if (!requestedSlug) {
    return Response.redirect(url.origin, 302);
  }

  try {
    if (!env.DB) {
      console.warn(`[OG MIDDLEWARE] ${siteSlug}: env.DB not available — OG tags will be empty. Check D1 binding in Pages dashboard.`);
      return await next();
    }

    const { article } = await resolveArticleBySlug(env.DB, requestedSlug);
    if (!article) {
      return await next();
    }

    if (article.canonical_slug && article.canonical_slug !== requestedSlug) {
      const redirectUrl = new URL(url.href);
      redirectUrl.searchParams.set('slug', article.canonical_slug);
      return Response.redirect(redirectUrl.toString(), 302);
    }

    const response = await next();
    const title = article.title;

    // Sanitizar la descripción para OG/Twitter cards:
    // - Quitar tags HTML
    // - Decodificar entidades (acentos, &amp;, etc.)
    // - Colapsar whitespace
    // - Cortar a 200 chars sin romper palabras
    const stripHtml = (html) => {
      if (!html) return '';
      return String(html)
        .replace(/<script[\s\S]*?<\/script>/gi, ' ')
        .replace(/<style[\s\S]*?<\/style>/gi, ' ')
        .replace(/<[^>]+>/g, ' ')
        .replace(/&nbsp;/gi, ' ')
        .replace(/&amp;/gi, '&')
        .replace(/&lt;/gi, '<')
        .replace(/&gt;/gi, '>')
        .replace(/&quot;/gi, '"')
        .replace(/&#39;/gi, "'")
        .replace(/&#[0-9]+;/g, ' ')
        .replace(/\s+/g, ' ')
        .trim();
    };
    const truncate = (text, max) => {
      if (!text) return '';
      if (text.length <= max) return text;
      const slice = text.substring(0, max);
      const lastSpace = slice.lastIndexOf(' ');
      return (lastSpace > 80 ? slice.substring(0, lastSpace) : slice) + '…';
    };
    const description = truncate(stripHtml(article.desc), 200);
    const normalizeImageUrl = (value) => {
      if (!value || typeof value !== 'string') return `${url.origin}/logo.svg`;

      let normalized = value.trim();

      if (!normalized || normalized.includes('undefined')) {
        return `${url.origin}/logo.svg`;
      }

      if (normalized.startsWith('//')) {
        normalized = `https:${normalized}`;
      } else if (normalized.startsWith('/')) {
        normalized = `${url.origin}${normalized}`;
      } else if (normalized.includes('pub-42bf42f47f554f9791e810e7d0f209d4.r2.dev') && !/^https?:\/\//i.test(normalized)) {
        normalized = `https://${normalized.replace(/^\/+/, '')}`;
      }

      if (/^http:\/\//i.test(normalized)) {
        normalized = normalized.replace(/^http:\/\//i, 'https://');
      }

      if (!/^https:\/\//i.test(normalized)) {
        return `${url.origin}/logo.svg`;
      }

      return normalized;
    };

    const image = normalizeImageUrl(article.image || '/logo.svg');

    const tableName = `ARTICULOS_SITIO_${siteSlug.toUpperCase()}`;

    try {
      await env.DB.prepare(`
        UPDATE ${tableName}
        SET WEB_URL = ?, WEB_FECHA = CASE WHEN WEB_FECHA IS NULL THEN datetime('now') ELSE WEB_FECHA END
        WHERE ID_PARAFRASEADO = ?
      `).bind(url.href, article.para_id).run();
    } catch (_) {}

    const escapeHtml = (text) => {
      if (!text) return '';
      return text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    };

    const escapedTitle = escapeHtml(title);
    const escapedDescription = escapeHtml(description);
    const escapedImage = escapeHtml(image);
    const escapedCanonicalUrl = escapeHtml(canonicalUrl);

     return new HTMLRewriter()
       .on('title', { element(el) { el.setInnerContent(title); } })
       .on('meta#page-desc', { element(el) { el.setAttribute('content', description); } })
       .on('meta#og-title', { element(el) { el.setAttribute('content', title); } })
       .on('meta#og-desc', { element(el) { el.setAttribute('content', description); } })
       .on('meta#og-image', { element(el) { el.setAttribute('content', image); } })
       .on('meta#og-url', { element(el) { el.setAttribute('content', canonicalUrl); } })
       .on('meta[property="og:type"]', { element(el) { el.setAttribute('content', 'article'); } })
       .on('link[rel="canonical"]', { element(el) { el.setAttribute('href', canonicalUrl); } })
       .on('head', {
         element(el) {
           // Solo se agregan las etiquetas que la plantilla no trae: las og:*
           // base las actualiza el bloque de arriba por id, y repetirlas hace
           // que Facebook tome la primera (la vieja).
           el.append(`
             <meta property="fb:app_id" content="2726604081032124" />
             <meta property="og:image:secure_url" content="${escapedImage}" />
             <meta property="og:image:alt" content="${escapedTitle}" />
             <meta property="og:updated_time" content="${new Date().toISOString()}" />
             <meta name="twitter:card" content="summary_large_image" />
             <meta name="twitter:title" content="${escapedTitle}" />
             <meta name="twitter:description" content="${escapedDescription}" />
             <meta name="twitter:image" content="${escapedImage}" />
             <meta name="twitter:image:alt" content="${escapedTitle}" />
             <meta name="robots" content="index, follow" />
           `, { html: true });
         }
       })
       .transform(response);
  } catch (e) {
    console.error('SEO Middleware Error:', e.message);
    return await next();
  }
}
