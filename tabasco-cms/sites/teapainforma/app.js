/* Runtime editorial compartido. Cada sitio aporta su CSS y su retícula;
   aquí sólo se rellenan los huecos con las notas del CMS. */
(() => {
  const raiz = document.body;
  const API = raiz.dataset.api;
  const SITE = raiz.dataset.site;
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const fecha = (iso) => {
    if (!iso) return '';
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return '';
    return d.toLocaleDateString('es-MX', {day: 'numeric', month: 'long', year: 'numeric'});
  };
  const corto = (iso) => {
    if (!iso) return '';
    const d = new Date(iso), ahora = Date.now(), dif = (ahora - d) / 36e5;
    if (dif < 1) return 'Hace minutos';
    if (dif < 24) return `Hace ${Math.round(dif)} h`;
    if (dif < 48) return 'Ayer';
    return d.toLocaleDateString('es-MX', {day: 'numeric', month: 'short'});
  };
  const url = (a) => `/articulo/${encodeURIComponent(a.slug || '')}`;
  // Si la foto no carga (los objetos de R2 caducan), la nota no se queda con un
  // recuadro gris: se marca la caja y la apertura se resuelve tipograficamente.
  window.__sinFoto = (im) => {
    const caja = im.closest('.slot-lead, .card');
    const span = document.createElement('span');
    span.className = 'ph-vacia-txt';
    span.textContent = String(im.alt || 'Sin imagen').slice(0, 40);
    im.replaceWith(span);
    if (caja) caja.classList.add('sin-foto');
  };
  const img = (a) => a.imageUrl
    ? `<img src="${esc(a.imageUrl)}" alt="${esc(a.title || '')}" loading="lazy" decoding="async" onerror="window.__sinFoto(this)">`
    : `<span class="ph-vacia-txt">${esc((a.category || 'Región').slice(0, 22))}</span>`;
  const kicker = (a) => `<span class="kicker">${esc(a.category || 'Región')}</span>`;
  const por = (a) => [esc(a.author || 'Redacción'), corto(a.publishedAt)].filter(Boolean).join(' · ');

  // El CMS corta la entradilla a ~200 caracteres a mitad de palabra: se
  // remata en punto o con puntos suspensivos para que no parezca un error.
  const entrada = (a) => {
    let t = String(a.excerpt || '').replace(/\s+/g, ' ').trim();
    if (!t) return '';
    if (/[.!?»”"'…]$/.test(t)) return esc(t);
    const corte = t.lastIndexOf('. ');
    t = corte > 80 ? t.slice(0, corte + 1)
                   : t.replace(/\s+\S*$/, '').replace(/[\s,;:]+$/, '') + '…';
    return esc(t);
  };

  const fig = (a) => (a.imageUrl ? `<figure class="ph">${img(a)}</figure>` : '');
  const R = {
    overlay: (a) => `<a class="slot-lead" href="${url(a)}">${fig(a)}
      <div class="lead-txt">${kicker(a)}<h1>${esc(a.title)}</h1><p>${entrada(a)}</p>
      <span class="byline">${por(a)}</span></div></a>`,
    lead: (a) => `<a class="slot-lead" href="${url(a)}">${fig(a)}
      <div class="lead-txt">${kicker(a)}<h1>${esc(a.title)}</h1><p>${entrada(a)}</p>
      <span class="byline">${por(a)}</span></div></a>`,
    'lead-text': (a) => `<a class="slot-lead" href="${url(a)}"><div class="lead-txt">${kicker(a)}<h1>${esc(a.title)}</h1>
      <p>${entrada(a)}</p><span class="byline">${esc(a.author || 'Redacción')} · ${fecha(a.publishedAt)}</span></div></a>`,
    'lead-img': (a) => `<a class="hero-img" href="${url(a)}"><figure class="ph">${img(a)}</figure>
      <span class="credit">${esc(a.category || 'Región')}</span></a>`,
    stack: (a) => `<article class="card card-text"><a href="${url(a)}">${kicker(a)}<h3>${esc(a.title)}</h3>
      <p>${entrada(a)}</p><span class="meta">${corto(a.publishedAt)}</span></a></article>`,
    brief: (a) => `<article class="card card-brief"><a href="${url(a)}">${kicker(a)}<h3>${esc(a.title)}</h3>
      <span class="meta">${corto(a.publishedAt)}</span></a></article>`,
    row: (a) => `<article class="card card-row"><a href="${url(a)}"><figure class="ph">${img(a)}</figure></a>
      <div>${kicker(a)}<h3><a href="${url(a)}">${esc(a.title)}</a></h3><span class="meta">${corto(a.publishedAt)}</span></div></article>`,
    index: (a) => `<article class="card card-index"><span class="num"></span><div>
      <h3><a href="${url(a)}">${esc(a.title)}</a></h3><p>${entrada(a)}</p>
      <span class="meta">${esc(a.category || '')} · ${corto(a.publishedAt)}</span></div></article>`,
    'imagen-arriba': (a) => `<article class="card"><a href="${url(a)}"><figure class="ph">${img(a)}</figure>
      ${kicker(a)}<h3>${esc(a.title)}</h3><p>${entrada(a)}</p><span class="meta">${corto(a.publishedAt)}</span></a></article>`,
    'fila-horizontal': (a) => `<article class="card card-horizontal"><a href="${url(a)}"><figure class="ph">${img(a)}</figure>
      <div>${kicker(a)}<h3>${esc(a.title)}</h3><p>${entrada(a)}</p><span class="meta">${corto(a.publishedAt)}</span></div></a></article>`,
    'solo-texto': (a) => `<article class="card card-text"><a href="${url(a)}">${kicker(a)}<h3>${esc(a.title)}</h3>
      <p>${entrada(a)}</p><span class="meta">${corto(a.publishedAt)}</span></a></article>`,
    'indice-numerado': (a) => `<article class="card card-index"><span class="num"></span><div>
      <h3><a href="${url(a)}">${esc(a.title)}</a></h3><p>${entrada(a)}</p>
      <span class="meta">${esc(a.category || '')} · ${corto(a.publishedAt)}</span></div></article>`,
    rank: (a) => `<li><a href="${url(a)}">${esc(a.title)}</a></li>`,
    quote: (a) => `<article class="card card-quote"><a href="${url(a)}"><blockquote>“${esc((a.excerpt || a.title || '').slice(0, 150))}”</blockquote>
      <span class="autor">${esc(a.author || 'Redacción')}</span></a></article>`,
  };

  const llenar = (pool, i) => pool[i % pool.length];

  // El ticker se llena en TODAS las vistas. Antes vivía solo dentro de
  // portada() y la página de nota (sin [data-slot]) lo dejaba pegado en
  // «Cargando…». Sin arts propias, trae las suyas de la API.
  async function llenarTicker(arts) {
  if (!arts) {
    const res = await fetch(`${API}/api/articles?site=${encodeURIComponent(SITE)}&limit=30`, {headers: {accept: 'application/json'}});
    if (!res.ok) return;
    const data = await res.json();
    arts = (data.articles || data.items || []).filter((a) => a && a.title);
  }
  if (!arts.length) return;
  const tk = document.querySelector('[data-ticker] .ticker-items');
  if (tk) {
    const modo = raiz.dataset.tickerModo || 'breaking';
    const liga = (a) => `<a href="${url(a)}">${esc(a.title)}</a>`;
    const eco = arts.filter((a) => /econom|finanz|mercado|turismo/i.test(String(a.category || '')));
    const cola = (modo === 'mercados' && eco.length ? eco : arts).slice(0, 7);
    const titulares = cola.map(liga).join('');
    tk.innerHTML = titulares + titulares;
    if (modo === 'mercados') {
      const nf = (v) => Number(v).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
      const cotiza = (etiqueta, valor) => `<span class="tk-quote">${etiqueta} <strong>${valor}</strong></span>`;
      Promise.all([
        fetch('https://api.frankfurter.dev/v1/latest?base=USD&symbols=MXN').then((r) => r.json()).catch(() => null),
        fetch('https://api.frankfurter.dev/v1/latest?base=EUR&symbols=MXN').then((r) => r.json()).catch(() => null),
        fetch('https://api.coinbase.com/v2/prices/BTC-USD/spot').then((r) => r.json()).catch(() => null),
      ]).then(([usd, eur, btc]) => {
        const q = [];
        if (usd && usd.rates && usd.rates.MXN) q.push(cotiza('USD/MXN', nf(usd.rates.MXN)));
        if (eur && eur.rates && eur.rates.MXN) q.push(cotiza('EUR/MXN', nf(eur.rates.MXN)));
        const p = btc && btc.data && btc.data.amount;
        if (p) q.push(cotiza('BTC/USD', nf(p)));
        if (!q.length) return;
        const bloque = q.join('');
        tk.innerHTML = bloque + bloque + titulares + titulares;
      });
    }
  }
  }

  async function portada() {
    const res = await fetch(`${API}/api/articles?site=${encodeURIComponent(SITE)}&limit=30`, {headers: {accept: 'application/json'}});
    if (!res.ok) throw new Error('api');
    const data = await res.json();
    const arts = (data.articles || data.items || []).filter((a) => a && a.title);
    if (!arts.length) return;
    let cursor = 0;
    const clave = (a) => a.slug || a.title || '';
    const usados = new Set();
    document.querySelectorAll('[data-slot]').forEach((slot) => {
      const n = parseInt(slot.dataset.n || '1', 10);
      const kind = slot.dataset.kind || 'solo-texto';
      // La apertura puede pedir sólo texto, sólo imagen o ambas: siempre usa
      // la nota principal, aunque el hueco no lleve la clase .slot-lead.
      if (slot.dataset.slot === 'lead' || kind === 'lead' || kind === 'overlay' ||
          kind === 'lead-text' || kind === 'lead-img') {
        const a = arts[0];
        slot.outerHTML = R[kind](a);
        usados.add(clave(a));
        return;
      }
      const piezas = [];
      while (piezas.length < n && cursor < arts.length) {
        const a = llenar(arts, cursor);
        cursor += 1;
        if (usados.has(clave(a))) continue;
        usados.add(clave(a));
        piezas.push(a);
      }
      slot.innerHTML = piezas.map((a) => R[kind](a)).join('');
      if (kind === 'index' || slot.dataset.kind === 'indice-numerado') {
        slot.querySelectorAll('.num').forEach((el, k) => { el.textContent = String(k + 1).padStart(2, '0'); });
      }
      if (slot.dataset.slot === 'side' || slot.dataset.slot === 'col1' || slot.dataset.slot === 'col2') return;
    });
    llenarTicker(arts);
    const lead = document.querySelector('.hero .slot-lead');
    if (lead && !lead.querySelector('h1')?.textContent && arts[0]) {
      // fallback si la portada no tenía hueco de apertura
    }
  }

  function adornos() {
    document.querySelectorAll('[data-hoy]').forEach((el) => {
      el.textContent = new Date().toLocaleDateString('es-MX', {weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'});
    });
    document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });
    const menu = document.querySelector('.nav-toggle');
    if (menu) menu.addEventListener('click', () => {
      const nav = menu.closest('.nav');
      const abierto = nav.classList.toggle('abierto');
      menu.setAttribute('aria-expanded', String(abierto));
    });
  }

  async function seccion() {
    const q = new URLSearchParams(location.search);
    const sec = (q.get('s') || 'región').trim();
    const grid = document.getElementById('sec-grid');
    const titulo = document.getElementById('sec-titulo');
    const desc = document.getElementById('sec-desc');
    const estado = document.getElementById('sec-estado');
    const bonito = sec.charAt(0).toUpperCase() + sec.slice(1);
    if (titulo) titulo.textContent = bonito;
    const res = await fetch(`${API}/api/articles?site=${encodeURIComponent(SITE)}&limit=60`, {headers: {accept: 'application/json'}});
    if (!res.ok) throw new Error('api');
    const data = await res.json();
    const todas = (data.articles || data.items || []).filter((a) => a && a.title);
    const norm = (x) => String(x || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
    const busca = norm(sec);
    let lista = todas.filter((a) => norm(a.category).includes(busca) || norm(a.region || '') === busca);
    let exacta = lista.length > 0;
    if (!exacta) lista = todas;
    const kind = grid.dataset.kind || 'imagen-arriba';
    grid.innerHTML = lista.slice(0, 24).map((a) => R[kind](a)).join('');
    grid.querySelectorAll('.num').forEach((el, k) => { el.textContent = String(k + 1).padStart(2, '0'); });
    if (estado) estado.remove();
    if (desc) {
      desc.textContent = exacta
        ? `${lista.length} nota${lista.length === 1 ? '' : 's'} de ${bonito} en ${document.body.dataset.medio || SITE}.`
        : `Todavía no hay notas de ${bonito}; esto es lo más reciente de ${document.body.dataset.medio || SITE}.`;
    }
    llenarTicker(todas);
  }

  const arrancar = () => {
    adornos();
    if (document.body.dataset.vista === 'seccion') {
      seccion().catch(() => {
        const e = document.getElementById('sec-estado');
        if (e) e.textContent = 'No se pudieron cargar las notas.';
      });
      return;
    }
    if (document.querySelector('[data-slot]')) {
      portada().catch(() => {
        document.querySelectorAll('[data-slot]').forEach((s) => { s.innerHTML = '<p class="art-estado">No se pudo cargar la edición. Intenta de nuevo.</p>'; });
      });
      return;
    }
    // Página de nota: sin [data-slot] ni vista de sección, pero su HTML sí
    // trae el marcado del ticker, que si no se queda en «Cargando…».
    if (document.querySelector('[data-ticker]')) {
      llenarTicker().catch(() => {});
    }
  };
  // Si el activo llega después de DOMContentLoaded (caché tibia, script al
  // final del body), el oyente nunca dispara y la portada queda en blanco.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', arrancar);
  } else {
    arrancar();
  }
})();
