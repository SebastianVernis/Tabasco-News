#!/usr/bin/env python3
"""Crea en n8n la tabla de datos «Tabasco Fuentes RSS» y (opcional) importa el
workflow de ingesta. No activa nada: el flujo queda inactivo hasta que la
cuenta de Cloudflare exista y se le asignen credenciales.

Requisitos: n8n DETENIDO (el contenedor escribe WAL sobre la misma base).

  docker stop n8n
  python3 scripts/seed_n8n_tabasco.py --apply
  docker start n8n

Sin --apply solo imprime el plan.
"""
import argparse
import json
import shutil
import sqlite3
import time
import uuid
from pathlib import Path

N8N = Path('/mnt/disco2/projects/n8n/.n8n/database.sqlite')
BACKUPS = Path('/home/sebastianvernis/backups')
WF = Path('/home/sebastianvernis/projects/Tabasco-News/workflows/tabasco-ingesta.json')
NOMBRE = 'Tabasco Fuentes RSS'
PROYECTO = 'HKl8cGZhcHyFvOpx'
TABLA_ID = 'tabasco_fuentes_rss'

# Fuentes verificadas el 28-nov-2026: HTTP 200 y XML con items.
FEEDS = [
    ('https://www.tabasco.gob.mx/rss', 'Gobierno de Tabasco', 'LOCAL', 1),
    ('https://laparednoticias.com/feed/', 'La Pared', 'LOCAL', 1),
    ('https://noticiastabasco.com/feed/', 'Noticias Tabasco', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Tabasco', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Fresnillo%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Fresnillo', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Jerez%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Jerez', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Guadalupe%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Guadalupe', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Sombrerete%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Sombrerete', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=R%C3%ADo%20Grande%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Río Grande', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Villanueva%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Villanueva', 'LOCAL', 1),
    ('https://news.google.com/rss/search?q=Tlaltenango%20Tabasco&hl=es-419&gl=MX&ceid=MX:es-419', 'Google News — Tlaltenango', 'LOCAL', 1),
    ('https://www.jornada.com.mx/rss/edicion.xml', 'La Jornada', 'NACIONAL', 1),
]


def crear_tabla(con):
    ahora = time.strftime('%Y-%m-%d %H:%M:%S')
    con.execute('INSERT INTO data_table (id,name,projectId,createdAt,updatedAt) VALUES (?,?,?,?,?)',
                (TABLA_ID, NOMBRE, PROYECTO, ahora, ahora))
    cols = [('FEED_URL', 'string'), ('NOMBRE', 'string'), ('CATEGORIA', 'string'),
            ('TARGET_SITES', 'string'), ('MAX_ARTICLES', 'number'), ('ACTIVA', 'boolean'),
            ('REGION', 'string')]
    for i, (nombre, tipo) in enumerate(cols):
        con.execute('INSERT INTO data_table_column (id,name,type,"index",dataTableId,createdAt,updatedAt)'
                    ' VALUES (?,?,?,?,?,?,?)',
                    (uuid.uuid4().hex[:16], nombre, tipo, i, TABLA_ID, ahora, ahora))
    con.execute(f'''CREATE TABLE data_table_user_{TABLA_ID} (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        FEED_URL TEXT, NOMBRE TEXT, CATEGORIA TEXT, TARGET_SITES TEXT,
        MAX_ARTICLES REAL, ACTIVA boolean, REGION TEXT,
        createdAt datetime(3) DEFAULT (STRFTIME('%Y-%m-%d %H:%M:%f','NOW')),
        updatedAt datetime(3) DEFAULT (STRFTIME('%Y-%m-%d %H:%M:%f','NOW')))''')
    for url, nombre, cat, maximo in FEEDS:
        con.execute(f'INSERT INTO data_table_user_{TABLA_ID} '
                    '(FEED_URL,NOMBRE,CATEGORIA,TARGET_SITES,MAX_ARTICLES,ACTIVA,REGION)'
                    ' VALUES (?,?,?,?,?,?,?)', (url, nombre, cat, '', maximo, 1, ''))


def importar_workflow(con):
    wf = json.loads(WF.read_text(encoding='utf-8'))
    wid = str(uuid.uuid4())
    ahora = time.strftime('%Y-%m-%d %H:%M:%S')
    con.execute('''INSERT INTO workflow_entity
        (id,name,active,nodes,connections,settings,staticData,pinData,versionId,triggerCount,meta,createdAt,updatedAt,isArchived,versionCounter)
        VALUES (?,?,0,?,?,?,?,?,?,0,?,?,?,0,1)''',
                (wid, wf['name'], json.dumps(wf['nodes'], ensure_ascii=False),
                 json.dumps(wf['connections'], ensure_ascii=False),
                 json.dumps(wf['settings'], ensure_ascii=False), None, json.dumps({}),
                 str(uuid.uuid4()), json.dumps(wf.get('meta', {})), ahora, ahora))
    return wid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    print(f'tabla: {NOMBRE} ({len(FEEDS)} fuentes)')
    print(f'workflow: {WF.name}')
    if not a.apply:
        print('\nDRY-RUN. Con --apply (n8n detenido) se crea la tabla y el flujo inactivo.')
        return
    BACKUPS.mkdir(parents=True, exist_ok=True)
    destino = BACKUPS / f"n8n-antes-tabasco-{time.strftime('%Y%m%d-%H%M')}.sqlite"
    shutil.copy2(N8N, destino)
    print(f'respaldo: {destino}')
    con = sqlite3.connect(N8N)
    try:
        existe = con.execute('select 1 from data_table where name=?', (NOMBRE,)).fetchone()
        if existe:
            print('la tabla ya existe: no se toca')
        else:
            crear_tabla(con)
            print(f'tabla creada con {len(FEEDS)} fuentes')
        wid = importar_workflow(con)
        con.commit()
        print(f'workflow importado e inactivo: {wid}')
    finally:
        con.close()
    print('levanta n8n: docker start n8n')


if __name__ == '__main__':
    main()
