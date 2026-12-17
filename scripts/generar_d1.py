#!/usr/bin/env python3
"""Genera la capa de datos de la flota de Zacatecas desde identidades.json:
- migrations/000_init_tabasco.sql  (maestra, SITIOS, usuarios, 50 tablas de sitio)
- seed_sitios.sql                 (una fila por sitio en SITIOS)
- src/config.js                   (SITIOS_LIST, SITE_DOMAIN_MAP, SITES_CONFIG, CORS)

Es idempotente: todo el DDL usa IF NOT EXISTS y el seed INSERT OR IGNORE.
"""
import json
from pathlib import Path

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
CMS = BASE / 'tabasco-cms'
IDS = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
API = 'https://tabasco-cms.tabascomx.workers.dev'

CABECERA = """-- Migracion: esquema de la red Tabasco (19 sitios, una sola D1)
-- Generado desde reportes/diseno/identidades.json; no editar a mano.

CREATE TABLE IF NOT EXISTS ARTICULOS_PARAFRASEADOS (
  ID TEXT PRIMARY KEY,
  TITULO_PARAFRASEADO TEXT NOT NULL,
  SLUG TEXT UNIQUE NOT NULL,
  CONTENIDO TEXT NOT NULL,
  DESCRIPCION_PARAFRASEADA TEXT,
  CATEGORIA TEXT DEFAULT 'NACIONAL',
  AUTOR TEXT DEFAULT 'Redaccion',
  FECHA_PUBLICACION TEXT DEFAULT CURRENT_TIMESTAMP,
  URL_IMAGEN TEXT,
  SOURCE_URL TEXT,
  ESTADO TEXT DEFAULT 'PUBLICADO',
  SITIO_DESTINO TEXT,
  CRIADO_EN TEXT DEFAULT CURRENT_TIMESTAMP,
  VALIDO_AI INTEGER DEFAULT NULL,
  VALIDADO_EN TEXT DEFAULT NULL,
  RAZON_INVALIDO TEXT DEFAULT NULL,
  META_TITLE TEXT,
  META_DESCRIPTION TEXT,
  FOCUS_KEYWORD TEXT,
  TAGS TEXT,
  READING_SCORE INTEGER,
  READING_ANALYSIS TEXT,
  STATE_HISTORY TEXT,
  DESTACADO INTEGER DEFAULT 0,
  VISTAS INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS ARTICULOS_CMS (
  ID TEXT PRIMARY KEY,
  TITULO TEXT NOT NULL,
  SLUG TEXT NOT NULL UNIQUE,
  DESCRIPCION TEXT,
  CONTENIDO TEXT,
  CATEGORIA TEXT,
  ID_AUTOR INTEGER,
  URL_IMAGEN TEXT,
  SITIOS_DESTINO TEXT,
  ESTADO TEXT DEFAULT 'BORRADOR',
  DESTACADO INTEGER DEFAULT 0,
  FECHA_CREACION TEXT DEFAULT CURRENT_TIMESTAMP,
  FECHA_PUBLICACION TEXT,
  FB_PUBLICADO INTEGER DEFAULT 0,
  FB_FECHA TEXT,
  FB_REQUERIDO INTEGER DEFAULT 0,
  FB_SITIOS_PUBLICADOS TEXT DEFAULT '',
  LEGACY_SLUG TEXT,
  META_TITLE TEXT,
  META_DESCRIPTION TEXT,
  FOCUS_KEYWORD TEXT,
  TAGS TEXT,
  READING_SCORE INTEGER,
  READING_ANALYSIS TEXT,
  STATE_HISTORY TEXT,
  FOREIGN KEY (ID_AUTOR) REFERENCES USUARIOS(ID)
);

CREATE INDEX IF NOT EXISTS idx_articulos_slug ON ARTICULOS_PARAFRASEADOS(SLUG);
CREATE INDEX IF NOT EXISTS idx_articulos_fecha ON ARTICULOS_PARAFRASEADOS(FECHA_PUBLICACION);
CREATE INDEX IF NOT EXISTS idx_articulos_categoria ON ARTICULOS_PARAFRASEADOS(CATEGORIA);

CREATE TABLE IF NOT EXISTS FB_TIMERS (
  SITE_SLUG TEXT PRIMARY KEY,
  ULTIMO_ENVIO TEXT,
  TOTAL_ENVIADOS INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS SITIOS (
  SLUG TEXT PRIMARY KEY,
  NOMBRE TEXT NOT NULL,
  TAGLINE TEXT,
  DOMINIO TEXT,
  FACEBOOK_ACTIVO INTEGER DEFAULT 1,
  FACEBOOK_PAGE_ID TEXT,
  FACEBOOK_TOKEN_SECRET TEXT
);

CREATE TABLE IF NOT EXISTS USUARIOS (
  ID TEXT PRIMARY KEY,
  EMAIL TEXT UNIQUE NOT NULL,
  NOMBRE TEXT,
  PASSWORD_HASH TEXT,
  ROL TEXT DEFAULT 'editor',
  ACTIVO INTEGER DEFAULT 1,
  CREADO_EN TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

TABLA = """
CREATE TABLE IF NOT EXISTS ARTICULOS_SITIO_{S} (
  ID TEXT PRIMARY KEY,
  ID_PARAFRASEADO TEXT NOT NULL,
  FECHA_ASIGNACION TEXT DEFAULT CURRENT_TIMESTAMP,
  FB_PUBLICADO INTEGER DEFAULT 0,
  FB_FECHA TEXT,
  FB_POST_ID TEXT,
  FOREIGN KEY (ID_PARAFRASEADO) REFERENCES ARTICULOS_PARAFRASEADOS(ID)
);
CREATE INDEX IF NOT EXISTS idx_art_{s}_para ON ARTICULOS_SITIO_{S}(ID_PARAFRASEADO);
"""


def main():
    sql = [CABECERA]
    for t in IDS:
        sql.append(TABLA.format(S=t['slug'].upper(), s=t['slug']))
    (CMS / 'migrations' / '000_init_tabasco.sql').write_text('\n'.join(sql), encoding='utf-8')

    filas = ',\n'.join(
        f"  ('{t['slug']}', '{t['nombre'].replace(chr(39), chr(39) * 2)}', "
        f"'{t['lema'].replace(chr(39), chr(39) * 2)}', 'https://{t['dominio']}')"
        for t in IDS)
    seed = ("-- Seed SITIOS de la red Tabasco (19)\n"
            "INSERT OR IGNORE INTO SITIOS (SLUG, NOMBRE, TAGLINE, DOMINIO) VALUES\n"
            f"{filas};\n")
    (CMS / 'seed_sitios.sql').write_text(seed, encoding='utf-8')

    cfg = ["// src/config.js — red Tabasco (19 sitios, una sola D1)",
           '', 'export const DEBUG = false;',
           'export const log = DEBUG ? console.log.bind(console) : () => {};',
           'export const error = DEBUG ? console.error.bind(console) : () => {};',
           'export const warn = DEBUG ? console.warn.bind(console) : () => {};',
           '', 'export const LOG_PREFIXES = {',
           "  FB: '[FB]', RSS: '[RSS INGEST]', CRON: '[CRON]',",
           "  CACHE: '[CACHE]', AUTH: '[Auth]', DB: '[DB]',", '};', '',
           '// CORS derivado: cada sitio es su propio proyecto de Pages.',
           'export const ALLOWED_ORIGINS = [']
    cfg += [f"  'https://{t['dominio']}'," for t in IDS]
    cfg += ["  'https://tabasco-cms.tabascomx.workers.dev',", '];', '',
            f'// SITIOS_LIST — {len(IDS)} sitios de tabasco-cms',
            'export const SITIOS_LIST = [']
    cfg += [f"  '{t['slug']}'," for t in IDS]
    cfg += ['];', '', "export const ADMIN_UI_URL = 'https://tabasco-cms.tabascomx.workers.dev/admin';",
            '', 'export const SITE_DOMAIN_MAP = {']
    cfg += [f"  {t['slug']}: 'https://{t['dominio']}'," for t in IDS]
    cfg += ['};', '', 'export const SITES_CONFIG = {']
    cfg += [f'  {t["slug"]}: {{ nombre: {json.dumps(t["nombre"], ensure_ascii=False)}, '
            f'tagline: {json.dumps(t["lema"], ensure_ascii=False)}, '
            f'dominio: \'https://{t["dominio"]}\' }},' for t in IDS]
    cfg += ['};', '']
    (CMS / 'src' / 'config.js').write_text('\n'.join(cfg), encoding='utf-8')

    print(f'{len(IDS)} sitios')
    print('migracion:', CMS / 'migrations' / '000_init_tabasco.sql')
    print('seed:', CMS / 'seed_sitios.sql')
    print('config:', CMS / 'src' / 'config.js')


if __name__ == '__main__':
    main()
