#!/usr/bin/env node
/* QA visual de la flota de Tabasco: mide desborde horizontal, tarjetas, ticker,
   hero y fotos rotas en escritorio (1440x900) y movil (390x844). Mockea la API
   con las notas de muestra de reportes/diseno/muestra-articulos.json.

   Uso: node scripts/qa_visual.js [--base http://127.0.0.1:8099] [--out carpeta]
                                  [--sitios a,b,c] [--shots]
*/
const fs = require('fs');
const path = require('path');
let chromium;
for (const p of ['playwright-core',
  '/mnt/disco2/tools/qa-tabasco/node_modules/playwright-core']) {
  try { chromium = require(p).chromium; break; } catch (_) { /* siguiente */ }
}
if (!chromium) throw new Error('falta playwright-core (npm i playwright-core en scratch/qa-tabasco)');

const RAIZ = '/home/sebastianvernis/projects/Tabasco-News';
const CACHE = '/home/sebastianvernis/.cache/ms-playwright';

function chrome() {
  const dirs = fs.readdirSync(CACHE).filter((d) => d.startsWith('chromium-'));
  for (const d of dirs) {
    const p = path.join(CACHE, d, 'chrome-linux64', 'chrome');
    if (fs.existsSync(p)) return p;
  }
  const shell = fs.readdirSync(CACHE).filter((d) => d.startsWith('chromium_headless_shell-'));
  for (const d of shell) {
    const p = path.join(CACHE, d, 'chrome-linux', 'headless_shell');
    if (fs.existsSync(p)) return p;
  }
  throw new Error('no encontre chromium en la cache');
}

function args() {
  const a = process.argv.slice(2), o = { base: 'http://127.0.0.1:8099', out: path.join(RAIZ, 'reportes/diseno/qa'), shots: false };
  for (let i = 0; i < a.length; i++) {
    if (a[i] === '--base') o.base = a[++i];
    else if (a[i] === '--out') o.out = a[++i];
    else if (a[i] === '--sitios') o.sitios = a[++i].split(',');
    else if (a[i] === '--shots') o.shots = true;
  }
  return o;
}

(async () => {
  const o = args();
  fs.mkdirSync(o.out, { recursive: true });
  const ids = JSON.parse(fs.readFileSync(path.join(RAIZ, 'reportes/diseno/identidades.json'), 'utf8'))
    .filter((t) => !o.sitios || o.sitios.includes(t.slug));
  const arts = JSON.parse(fs.readFileSync(path.join(RAIZ, 'reportes/diseno/muestra-articulos.json'), 'utf8'));
  const browser = await chromium.launch({ executablePath: chrome(), args: ['--no-sandbox'] });
  const salida = [];
  const vistas = [
    { nombre: 'desktop', width: 1440, height: 900, isMobile: false },
    { nombre: 'mobile', width: 390, height: 844, isMobile: true },
  ];

  for (const t of ids) {
    for (const v of vistas) {
      const ctx = await browser.newContext({
        viewport: { width: v.width, height: v.height },
        deviceScaleFactor: v.isMobile ? 2 : 1,
        isMobile: v.isMobile,
        userAgent: v.isMobile
          ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
          : undefined,
      });
      const page = await ctx.newPage();
      const errs = [];
      page.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
      await page.route('http://127.0.0.1:8099/**', async (route) => {
        // Los sitios usan rutas absolutas (/tema.css) porque en producción cada
        // uno es su propio dominio; en la vista local cuelgan de /<slug>/.
        const u = new URL(route.request().url());
        if (u.pathname.startsWith(`/${t.slug}/`)) return route.continue();
        const f = path.join(RAIZ, 'tabasco-cms/sites', t.slug, decodeURIComponent(u.pathname));
        if (fs.existsSync(f) && fs.statSync(f).isFile()) return route.fulfill({ path: f });
        return route.continue();
      });
      await page.route(/\/api\/articles/, (r) => r.fulfill({
        status: 200, contentType: 'application/json',
        headers: { 'access-control-allow-origin': '*' },
        body: JSON.stringify({ articles: arts[t.slug] || arts.default }),
      }));
      await page.route('**/muestra/*.jpg', (r) => r.fulfill({
        status: 200, contentType: 'image/jpeg',
        body: fs.readFileSync(path.join(RAIZ, 'reportes/diseno/muestra/muestra1.jpg')),
      }));
      await page.goto(`${o.base}/${t.slug}/?cb=${Date.now()}`, { waitUntil: 'networkidle' });
      await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
      await page.waitForTimeout(600);
      await page.evaluate(() => window.scrollTo(0, 0));
      const m = await page.evaluate(() => {
        const doc = document.documentElement, body = document.body;
        const h1 = document.querySelector('h1');
        const hero = document.querySelector('.hero');
        const title = document.querySelector('.hero h1, .hero [data-title]');
        const r = (e) => (e ? e.getBoundingClientRect() : null);
        const hr = r(hero), tr = r(title);
        return {
          innerWidth: window.innerWidth,
          scrollWidth: Math.max(doc.scrollWidth, body.scrollWidth),
          cards: document.querySelectorAll('.card, .slot-lead').length,
          h1: h1 ? h1.textContent.trim().slice(0, 80) : '',
          heroTitle: title ? title.textContent.trim().slice(0, 90) : '',
          heroClip: hr && tr ? Math.round(tr.top - hr.top) : null,
          heroOverflow: hr && tr ? Math.round(tr.bottom - hr.bottom) : null,
          ticker: (document.querySelector('[data-ticker] .ticker-label') || {}).textContent || '',
          modo: (document.querySelector('[data-ticker]') || {}).dataset?.modo || '',
          tickerItems: document.querySelectorAll('[data-ticker] .ticker-items a, [data-ticker] .tk-quote').length,
          roto: [...document.images].filter((i) => i.complete && i.naturalWidth === 0).length,
          legales: ['acerca-de.html', 'contacto.html', 'privacidad.html', 'terminos.html']
            .filter((f) => !document.querySelector(`a[href="/${f}"]`)).length,
          year: (document.querySelector('[data-year]') || {}).textContent || '',
        };
      });
      const archivo = `${t.slug}-${v.nombre}`;
      if (o.shots) {
        await page.screenshot({ path: path.join(o.out, `${archivo}.jpg`), type: 'jpeg', quality: 80, fullPage: v.nombre === 'desktop' });
      }
      salida.push({ slug: t.slug, vista: v.nombre, arquetipo: t.arquetipo, ticker_esperado: t.ticker, errs, ...m });
      await ctx.close();
    }
  }
  await browser.close();
  fs.writeFileSync(path.join(o.out, 'qa.json'), JSON.stringify(salida, null, 1));
  const fallos = salida.filter((s) => s.scrollWidth > s.innerWidth + 1 || s.cards === 0 || s.roto > 0 || s.errs.length);
  const tickerMal = salida.filter((s) => s.modo !== s.ticker_esperado || s.tickerItems === 0);
  console.log(JSON.stringify({
    sitios: ids.length, vistas: salida.length, fallos: fallos.length, ticker_mal: tickerMal.length,
    detalle: fallos.slice(0, 8).map((f) => ({ s: f.slug, v: f.vista, sw: f.scrollWidth, iw: f.innerWidth, cards: f.cards, roto: f.roto, errs: f.errs })),
    ticker: tickerMal.slice(0, 5).map((f) => ({ s: f.slug, modo: f.modo, esperado: f.ticker_esperado, n: f.tickerItems })),
  }, null, 1));
})();
