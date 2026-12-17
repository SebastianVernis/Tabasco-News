// src/cron/master.js — Orquestador principal del cron job

import { runRSSIngest } from './rss-ingest.js';
import { processFBTimer, processFBRetries } from './facebook.js';
import { updateTickerData } from './ticker.js';
import { notifyTelegram } from '../utils/helpers.js';

// ============================================================
// runMasterCron — Ejecuta todas las tareas programadas
// Orden: 1) RSS Ingestion → 2) Facebook Timer → 3) Ticker
// ============================================================
export async function runMasterCron(env) {
  console.log('[CRON] Starting runMasterCron...');
  const status = { lastRun: new Date().toISOString(), tasks: {} };

  // 1. RSS Ingestion — DESHABILITADO (2026-12-14): la ingesta la corre n8n
  //    (workflow «Tabasco — Ingesta RSS (50 sitios)», 8/12/16/20) y este
  //    cron no debe competir ni duplicar notas. Para reactivar, restaurar el
  //    bloque original que llamaba a runRSSIngest(env).
  status.tasks.ingest = 'deshabilitado (ingesta en n8n)';
  console.log('[CRON] RSS ingestion deshabilitado — la ingesta la hace n8n');

  // 2. Facebook Timer — DESHABILITADO (2026-12-16): la red no tiene tokens de
  //    OAuth de páginas FB, así que timer+retry solo quemaban presupuesto KV
  //    (50 intentos permanentes por tick, cf. references/kv-limits-tabasco-2026-12.md).
  //    Para reactivar: restaurar las llamadas a processFBTimer(env) y
  //    processFBRetries(env) tras re-OAuth-ear páginas y guardar los tokens.
  status.tasks.fb = 'deshabilitado (sin tokens FB)';
  console.log('[CRON] Facebook Timer deshabilitado — sin tokens FB de página');

  // 3. Ticker update
  try {
    console.log('[CRON] Updating ticker data...');
    await updateTickerData(env);
    status.tasks.ticker = 'OK';
    console.log('[CRON] Ticker update complete');
  } catch (e) {
    console.error('[CRON] Ticker error:', e.message);
    status.tasks.ticker = `Error: ${e.message}`;
  }

  await env.ARTICLES_KV.put('cron_status', JSON.stringify(status));

  await notifyTelegram(env, {
    type: 'cron_summary',
    message: `Cron completado — Ingesta: ${status.tasks.ingest}, FB: ${status.tasks.fb}, Ticker: ${status.tasks.ticker}`,
    details: status.tasks
  });

  console.log('[CRON] Cron complete');
  return status;
}
