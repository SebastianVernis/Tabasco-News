/* Página de nota: carga la pieza por slug y arma el cuerpo.
   La URL canónica es /articulo/<slug>; el middleware de Functions ya reescribe
   los metadatos para los bots, esto cubre al lector y a los enlaces internos. */
(() => {
  const raiz = document.body;
  const API = raiz.dataset.api;
  const SITE = raiz.dataset.site;
  const MEDIO = raiz.dataset.medio || SITE;
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const q = new URLSearchParams(location.search);
  const enRuta = decodeURIComponent(location.pathname.replace(/^\/articulo\/?/, '').replace(/\/$/, ''));
  const slug = q.get('slug') || (enRuta && !enRuta.includes('.') ? enRuta : '');
  const estado = document.getElementById('art-estado');
  const cuerpo = document.getElementById('art-cuerpo');

  const fecha = (iso) => iso ? new Date(iso).toLocaleDateString('es-MX', {day: 'numeric', month: 'long', year: 'numeric'}) : '';
  const meta = (prop, val) => {
    let el = document.querySelector(`meta[property="${prop}"],meta[name="${prop}"]`);
    if (!el) { el = document.createElement('meta'); el.setAttribute(prop.startsWith('og:') ? 'property' : 'name', prop); document.head.appendChild(el); }
    el.setAttribute('content', val);
  };

  function minutos(html) {
    const texto = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    const n = texto ? texto.split(' ').length : 0;
    return Math.max(1, Math.round(n / 210));
  }

  function jsonLd(a) {
    const datos = {
      '@context': 'https://schema.org', '@type': 'NewsArticle',
      headline: a.title, description: a.excerpt || '', datePublished: a.publishedAt || undefined,
      dateModified: a.updatedAt || a.publishedAt || undefined,
      author: {'@type': 'Person', name: a.author || 'Redacción'},
      publisher: {'@type': 'NewsMediaOrganization', name: MEDIO},
      image: a.imageUrl ? [a.imageUrl] : undefined,
      articleSection: a.category || undefined,
      mainEntityOfPage: location.href,
      inLanguage: 'es-MX',
    };
    const s = document.createElement('script');
    s.type = 'application/ld+json';
    s.textContent = JSON.stringify(datos);
    document.head.appendChild(s);
  }

  function pintar(a) {
    document.title = `${a.title} — ${MEDIO}`;
    meta('description', (a.excerpt || '').slice(0, 200));
    meta('og:title', a.title || '');
    meta('og:description', (a.excerpt || '').slice(0, 200));
    meta('og:url', location.href);
    meta('og:type', 'article');
    if (a.imageUrl) meta('og:image', a.imageUrl);
    const can = document.querySelector('link[rel="canonical"]');
    if (can) can.setAttribute('href', location.href);

    document.getElementById('art-kicker').textContent = a.category || 'Región';
    document.getElementById('art-titulo').textContent = a.title || '';
    const deck = document.getElementById('art-deck');
    if (a.excerpt) deck.textContent = a.excerpt; else deck.remove();
    document.getElementById('art-autor').textContent = a.author || 'Redacción';
    document.getElementById('art-fecha').textContent = fecha(a.publishedAt);

    let html = a.content || '';
    if (!html) html = `<p>${esc(a.excerpt || '')}</p>`;
    else if (!/<p|<div|<blockquote|<iframe|<figure/i.test(html)) {
      html = html.split(/\n{2,}/).map((p) => `<p>${esc(p.trim())}</p>`).join('');
    }

    const lect = document.getElementById('art-lectura');
    if (lect) lect.textContent = `${minutos(html)} min de lectura`;

    const fig = document.getElementById('art-fig');
    if (a.imageUrl) {
      const im = fig.querySelector('img');
      im.src = a.imageUrl; im.alt = a.title || '';
      im.onerror = function () { this.onerror = null; const f = this.closest('figure'); if (f) f.classList.add('ph'); this.remove(); };
      const cap = fig.querySelector('figcaption');
      if (cap) cap.textContent = a.category ? `${a.category} · ${a.author || 'Redacción'}` : '';
    } else { fig.remove(); }

    const cuerpoEl = document.getElementById('art-body');
    cuerpoEl.innerHTML = html;
    if (cuerpoEl.innerHTML.includes('instagram-media')) {
      const s = document.createElement('script'); s.src = '//www.instagram.com/embed.js'; s.async = true; document.body.appendChild(s);
    }

    const u = encodeURIComponent(location.href), tx = encodeURIComponent(a.title || '');
    document.getElementById('share-fb').href = `https://www.facebook.com/sharer/sharer.php?u=${u}`;
    document.getElementById('share-x').href = `https://twitter.com/intent/tweet?url=${u}&text=${tx}`;
    document.getElementById('share-wa').href = `https://wa.me/?text=${tx}%20${u}`;
    const copiar = document.getElementById('share-copiar');
    if (copiar) copiar.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(location.href); copiar.textContent = 'Enlace copiado'; }
      catch (_) { copiar.textContent = 'Copia la barra de direcciones'; }
    });

    jsonLd(a);
    cuerpo.hidden = false;
    estado.remove();
    cargarRelacionadas(a);
    progreso();
  }

  async function cargarRelacionadas(a) {
    try {
      const res = await fetch(`${API}/api/articles?site=${encodeURIComponent(SITE)}&limit=12`);
      const data = await res.json();
      const todas = (data.articles || data.items || []).filter((x) => x && x.slug !== a.slug && x.title);
      const misma = todas.filter((x) => (x.category || '') === (a.category || ''));
      const otras = [...misma, ...todas.filter((x) => !misma.includes(x))].slice(0, 3);
      const rank = document.getElementById('art-rank');
      if (rank) {
        rank.innerHTML = todas.slice(0, 6)
          .map((x) => `<li><a href="/articulo/${encodeURIComponent(x.slug)}">${esc(x.title)}</a></li>`)
          .join('');
      }
      const cont = document.getElementById('art-relacionadas');
      if (!otras.length || !cont) { if (cont) cont.remove(); return; }
      cont.innerHTML = `<h2>Sigue leyendo</h2><div class="grid-relacionadas">${otras.map((x) => `
        <article class="card"><a href="/articulo/${encodeURIComponent(x.slug)}">
        ${x.imageUrl ? `<figure class="ph"><img src="${esc(x.imageUrl)}" alt="${esc(x.title)}" loading="lazy"></figure>` : ''}
        <span class="kicker">${esc(x.category || 'Región')}</span><h3>${esc(x.title)}</h3></a></article>`).join('')}</div>`;
    } catch (_) {}
  }

  function progreso() {
    const barra = document.getElementById('art-progreso');
    if (!barra) return;
    const avance = () => {
      const alto = document.documentElement.scrollHeight - innerHeight;
      barra.style.transform = `scaleX(${alto > 0 ? Math.min(1, scrollY / alto) : 0})`;
    };
    addEventListener('scroll', avance, {passive: true});
    avance();
  }

  (async () => {
    if (!slug) { estado.textContent = 'Falta el identificador de la nota.'; return; }
    try {
      const res = await fetch(`${API}/api/articles/${encodeURIComponent(slug)}`);
      if (!res.ok) throw new Error('404');
      const data = await res.json();
      const a = data.article || data;
      if (!a || !a.title) throw new Error('vacio');
      pintar(a);
    } catch (e) {
      estado.innerHTML = `No encontramos esta nota. <a href="/">Volver a la portada</a>`;
    }
  })();
})();
