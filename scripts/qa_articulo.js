#!/usr/bin/env node
/* Verifica la pagina de nota (no solo la portada): titulo, cuerpo, fecha,
   autor, relacionados y botones de compartir. Mockea la API con la muestra.

   Uso: node scripts/qa_articulo.js [--base http://127.0.0.1:8099] [--sitios a,b]
*/
const fs = require('fs');
const path = require('path');
let chromium;
for (const p of ['playwright-core',
  '/mnt/disco2/tools/qa-tabasco/node_modules/playwright-core']) {
  try { chromium = require(p).chromium; break; } catch (_) { /* siguiente */ }
}
const RAIZ = '/home/sebastianvernis/projects/Tabasco-News';
const CACHE = '/home/sebastianvernis/.cache/ms-playwright';

function chrome() {
  const d = fs.readdirSync(CACHE).filter((x) => x.startsWith('chromium-'));
  for (const x of d) {
    const p = path.join(CACHE, x, 'chrome-linux64', 'chrome');
    if (fs.existsSync(p)) return p;
  }
  throw new Error('sin chromium');
}

(async () => {
  const argv = process.argv.slice(2);
  const base = argv.includes('--base') ? argv[argv.indexOf('--base') + 1] : 'http://127.0.0.1:8099';
  const solo = argv.includes('--sitios') ? argv[argv.indexOf('--sitios') + 1].split(',') : null;
  const ids = JSON.parse(fs.readFileSync(path.join(RAIZ, 'reportes/diseno/identidades.json'), 'utf8'))
    .filter((t) => !solo || solo.includes(t.slug));
  const arts = JSON.parse(fs.readFileSync(path.join(RAIZ, 'reportes/diseno/muestra-articulos.json'), 'utf8'));
  const browser = await chromium.launch({ executablePath: chrome(), args: ['--no-sandbox'] });
  const salida = [];

  for (const t of ids) {
    const nota = (arts[t.slug] || arts.default)[0];
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await ctx.newPage();
    const errs = [];
    page.on('pageerror', (e) => errs.push(String(e).slice(0, 140)));
    await page.route('http://127.0.0.1:8099/**', async (route) => {
      const u = new URL(route.request().url());
      if (u.pathname.startsWith(`/${t.slug}/`)) return route.continue();
      const f = path.join(RAIZ, 'tabasco-cms/sites', t.slug, decodeURIComponent(u.pathname));
      if (fs.existsSync(f) && fs.statSync(f).isFile()) return route.fulfill({ path: f });
      return route.continue();
    });
    await page.route(/\/api\/articles/, (r) => {
      const m = r.request().url().match(/\/api\/articles\/([^?]+)/);
      const body = m ? nota : { articles: arts[t.slug] || arts.default };
      return r.fulfill({ status: 200, contentType: 'application/json',
        headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' },
        body: JSON.stringify(body) });
    });
    await page.route('**/muestra/*.jpg', (r) => r.fulfill({
      status: 200, contentType: 'image/jpeg',
      body: fs.readFileSync(path.join(RAIZ, 'reportes/diseno/muestra/muestra1.jpg')),
    }));
    await page.goto(`${base}/${t.slug}/articulo/?slug=${encodeURIComponent(nota.slug)}&cb=${Date.now()}`,
      { waitUntil: 'networkidle' });
    await page.waitForTimeout(500);
    const m = await page.evaluate(() => ({
      titulo: (document.querySelector('#art-titulo') || {}).textContent || '',
      parrafos: document.querySelectorAll('#art-body p').length,
      autor: (document.querySelector('#art-autor') || {}).textContent || '',
      fecha: (document.querySelector('#art-fecha') || {}).textContent || '',
      relacionados: document.querySelectorAll('#art-relacionadas a').length,
      compartir: document.querySelectorAll('.art-share a, .art-share button').length,
      ticker: (document.querySelector('[data-ticker] .ticker-label') || {}).textContent || '',
      sw: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth),
      iw: window.innerWidth,
    }));
    salida.push({ slug: t.slug, errs, ...m });
    await ctx.close();
  }
  await browser.close();
  const mal = salida.filter((s) => !s.titulo || s.parrafos < 2 || s.sw > s.iw + 1 || s.errs.length);
  console.log(JSON.stringify({ notas: salida.length, mal: mal.length,
    detalle: mal.slice(0, 8).map((s) => ({ s: s.slug, t: s.titulo.slice(0, 40), p: s.parrafos, sw: s.sw, iw: s.iw, e: s.errs })) }, null, 1));
})();
