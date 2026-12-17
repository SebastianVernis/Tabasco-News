#!/usr/bin/env python3
"""Construye workflows/tabasco-ingesta.json reutilizando los nodos ya probados
del flujo de Oaxaca (n8n): RSS por fuente, limpieza, parafrasis con el modelo
del gateway y publicacion en el CMS de Tabasco.

No toca la base de n8n: escribe un JSON importable. Al importarlo hay que
asignar dos credenciales (modelo y cabecera del CMS) en la UI.
"""
import copy
import json
import sqlite3
import uuid
from pathlib import Path

BASE = Path('/home/sebastianvernis/projects/Tabasco-News')
N8N_DB = '/mnt/disco2/projects/n8n/.n8n/database.sqlite'
FUENTE = 'OHJ2NdDx67PCmT1G'   # NexoPress — Ingesta RSS Producción (Oaxaca)
OUT = BASE / 'workflows' / 'tabasco-ingesta.json'
IDS = json.loads((BASE / 'reportes' / 'diseno' / 'identidades.json').read_text(encoding='utf-8'))
SLUGS = [t['slug'] for t in IDS]
API = 'https://tabasco-cms.tabascomx.workers.dev'

PROMPT = """Eres editor de una red de 50 medios locales de Tabasco, Tabasco. Recibes una nota de una fuente externa y la reescribes para publicarla.

REGLAS DE REDACCIÓN (obligatorias):
- Escribe en espanol de Mexico, tono neutral, 4 a 6 parrafos, entre 350 y 600 palabras.
- NO copies frases completas del original: parafrasea. No dejes marcas de agua, URLs, firmas, "Leer mas", ni menciones a otros medios.
- NO inventes datos, cifras, nombres, cargos ni citas que no aparezcan en el texto. Si falta un dato, se omite.
- El titulo debe ser directo, de 40 a 90 caracteres, sin clickbait y sin mayusculas sostenidas.
- La descripcion es un resumen de una o dos frases (maximo 200 caracteres).
- El slug va en minusculas, sin acentos, sin signos, con guiones entre palabras.
- CATEGORIA debe ser una de: NACIONAL, POLITICA, ECONOMIA, SEGURIDAD, MUNICIPIOS, DEPORTES, CULTURA, TURISMO, INTERNACIONAL.

REGLA DEL VINCULO LOCAL (critica):
- Solo escribe ANGULO_LOCAL si el texto menciona explicitamente Tabasco, Tabasco, un municipio tabascono o un hecho que ocurre ahi. En ese caso resume en una frase el impacto local.
- Si la nota es nacional o internacional sin relacion verificable con Tabasco, deja ANGULO_LOCAL como cadena vacia y no agregues contexto local inventado.

Devuelve exactamente el JSON del esquema, sin texto adicional."""

ESQUEMA = json.dumps({'data': {
    'TITULO': 'Titulo directo de la nota',
    'DESCRIPCION': 'Resumen de una o dos frases',
    'CONTENIDO': 'Cuerpo completo en 4 a 6 parrafos',
    'SLUG': 'titulo-directo-de-la-nota',
    'CATEGORIA': 'NACIONAL',
    'ANGULO_LOCAL': '',
}}, ensure_ascii=False, indent=1)


def nodos_fuente():
    con = sqlite3.connect(N8N_DB)
    con.row_factory = sqlite3.Row
    raw = con.execute('select nodes from workflow_entity where id=?', (FUENTE,)).fetchone()
    return {n['name']: n for n in json.loads(raw['nodes'])}


def nid():
    return str(uuid.uuid4())


def main():
    meta = json.loads((BASE / 'workflows' / '.meta.json').read_text()) if (BASE / 'workflows' / '.meta.json').exists() else {}
    src = nodos_fuente()
    W = {}

    def copia(nombre, nuevo=None, **params):
        n = copy.deepcopy(src[nombre])
        n['id'] = nid()
        n['name'] = nuevo or nombre
        n['parameters'].update(params) if params else None
        W[n['name']] = n
        return n

    copia('Cada 3 horas', 'Cada 2 horas', rule={'interval': [{'field': 'hours', 'hoursInterval': 2}]})
    # Las fuentes viven en el propio nodo: el nodo Data Table no carga en
    # ejecuciones por CLI y no aporta nada que no quepa en una lista.
    import seed_n8n_tabasco as S
    filas = ',\n'.join(
        '  {json: {FEED_URL: %r, NOMBRE: %r, CATEGORIA: %r, MAX_ARTICLES: %d}}' % (u, n, c, m)
        for u, n, c, m in S.FEEDS)
    fuentes = {
        'id': nid(), 'name': 'Fuentes RSS', 'type': 'n8n-nodes-base.code',
        'typeVersion': 2, 'position': [-460, 160],
        'parameters': {'mode': 'runOnceForAllItems', 'jsCode': f'return [\n{filas}\n];'},
    }
    W[fuentes['name']] = fuentes
    copia('Read RSS', 'Leer RSS')

    enrich = copy.deepcopy(src['Enrich with Feed Meta'])
    enrich['id'] = nid()
    enrich['name'] = 'Enriquecer con la fuente'
    enrich['parameters']['jsCode'] = enrich['parameters']['jsCode'].replace("$('Loop Feeds')", "$('Fuentes RSS')")
    # La mayoria de los feeds no traen enclosure: la foto va en el HTML.
    enrich['parameters']['jsCode'] = enrich['parameters']['jsCode'].replace(
        "imageUrl: (j.enclosure && j.enclosure.url) || '',",
        "imageUrl: (j.enclosure && j.enclosure.url) || ((String(j['content:encoded'] || j.content || '').match(/<img[^>]+src=[\"']([^\"']+)/i) || [])[1] || ''),")

    W[enrich['name']] = enrich

    copia('Limit per Feed', 'Tope por corrida', maxItems=12)
    copia('Clean Article', 'Limpiar nota')

    dedupe = {
        'id': nid(), 'name': 'Deduplicar por origen', 'type': 'n8n-nodes-base.code',
        'typeVersion': 2, 'position': [-40, 0],
        'parameters': {'mode': 'runOnceForAllItems', 'jsCode': DEDUPE_JS},
    }
    W[dedupe['name']] = dedupe

    extractor = copy.deepcopy(src['Information Extractor'])
    extractor['id'] = nid()
    extractor['name'] = 'Parafrasear (Tabasco)'
    extractor['parameters'] = {
        'text': '={{ JSON.stringify($json).slice(0, 12000) }}',
        'schemaType': 'fromJson',
        'jsonSchemaExample': ESQUEMA,
        'options': {'systemPromptTemplate': PROMPT},
    }
    W[extractor['name']] = extractor

    modelo = copy.deepcopy(src['Ollama Chat Model1'])
    modelo['id'] = nid()
    modelo['name'] = 'Modelo (OmniRoute)'
    modelo['parameters'] = {'model': {'__rl': True, 'value': 'privado', 'mode': 'id'},
                            'options': {'maxTokens': 1800}}
    W[modelo['name']] = modelo

    reparto = {
        'id': nid(), 'name': 'Reparto a 50 sitios',
        'type': 'n8n-nodes-base.code', 'typeVersion': 2,
        'position': [-200, 420],
        'parameters': {'mode': 'runOnceForAllItems', 'jsCode': REPARTO_JS},
    }
    W[reparto['name']] = reparto

    publicar = {
        'id': nid(), 'name': 'Publicar en el CMS',
        'type': 'n8n-nodes-base.httpRequest', 'typeVersion': 4.2,
        'position': [20, 420],
        'parameters': {
            'method': 'POST',
            'url': f'{API}/api/articles/bulk',
            'authentication': 'genericCredentialType',
            'genericAuthType': 'httpHeaderAuth',
            'sendBody': True,
            'specifyBody': 'json',
            'jsonBody': '={{ { articles: $json.articles } }}',
            'options': {'response': {}, 'timeout': 30000},
        },
        'credentials': {'httpHeaderAuth': {'id': meta.get('cred_id', 'REEMPLAZA'), 'name': 'Tabasco CMS (Bearer)'}},
    }
    W[publicar['name']] = publicar

    ok = {
        'id': nid(), 'name': '¿Publicó?',
        'type': 'n8n-nodes-base.if', 'typeVersion': 2.2,
        'position': [240, 420],
        'parameters': {'conditions': {
            'options': {'caseSensitive': True, 'leftValue': '', 'typeValidation': 'loose', 'version': 2},
            'conditions': [{'id': nid(), 'leftValue': '={{ $json.inserted }}', 'rightValue': 0,
                            'operator': {'type': 'number', 'operation': 'gt'}}],
            'combinator': 'and'}},
    }
    W[ok['name']] = ok

    alerta = {
        'id': nid(), 'name': 'Aviso de fallo',
        'type': 'n8n-nodes-base.telegram', 'typeVersion': 1.2,
        'position': [460, 580],
        'parameters': {'chatId': '7981562475',
                       'text': '=Ingesta Tabasco: {{ $json.errors ? JSON.stringify($json.errors).slice(0,400) : "sin notas publicadas" }}',
                       'additionalFields': {}},
        'credentials': {'telegramApi': {'id': '53W632fSSNwofwLF', 'name': 'Telegram account'}},
    }
    W[alerta['name']] = alerta

    manual = {
        'id': nid(), 'name': 'Ejecutar manual',
        'type': 'n8n-nodes-base.manualTrigger', 'typeVersion': 1,
        'position': [-680, 420], 'parameters': {},
    }
    W[manual['name']] = manual

    ewt = {
        'id': nid(), 'name': 'Entrada CLI',
        'type': 'n8n-nodes-base.executeWorkflowTrigger', 'typeVersion': 1,
        'position': [-680, 620], 'parameters': {},
    }
    W[ewt['name']] = ewt

    C = {
        'Entrada CLI': {'main': [[{'node': 'Fuentes RSS', 'type': 'main', 'index': 0}]]},
        'Ejecutar manual': {'main': [[{'node': 'Fuentes RSS', 'type': 'main', 'index': 0}]]},
        'Cada 2 horas': {'main': [[{'node': 'Fuentes RSS', 'type': 'main', 'index': 0}]]},
        'Fuentes RSS': {'main': [[{'node': 'Leer RSS', 'type': 'main', 'index': 0}]]},
        'Leer RSS': {'main': [[{'node': 'Enriquecer con la fuente', 'type': 'main', 'index': 0}]]},
        'Enriquecer con la fuente': {'main': [[{'node': 'Tope por corrida', 'type': 'main', 'index': 0}]]},
        'Tope por corrida': {'main': [[{'node': 'Limpiar nota', 'type': 'main', 'index': 0}]]},
        'Limpiar nota': {'main': [[{'node': 'Deduplicar por origen', 'type': 'main', 'index': 0}]]},
        'Deduplicar por origen': {'main': [[{'node': 'Parafrasear (Tabasco)', 'type': 'main', 'index': 0}]]},
        'Parafrasear (Tabasco)': {'main': [[{'node': 'Reparto a 50 sitios', 'type': 'main', 'index': 0}]]},
        'Modelo (OmniRoute)': {'ai_languageModel': [[{'node': 'Parafrasear (Tabasco)', 'type': 'ai_languageModel', 'index': 0}]]},
        'Reparto a 50 sitios': {'main': [[{'node': 'Publicar en el CMS', 'type': 'main', 'index': 0}]]},
        'Publicar en el CMS': {'main': [[{'node': '¿Publicó?', 'type': 'main', 'index': 0}]]},
        '¿Publicó?': {'main': [[], [{'node': 'Aviso de fallo', 'type': 'main', 'index': 0}]]},
    }

    meta = json.loads((BASE / 'workflows' / '.meta.json').read_text()) if (BASE / 'workflows' / '.meta.json').exists() else {}
    wf = {'id': meta.get('workflow_id', str(uuid.uuid4())), 'versionId': meta.get('version_id', str(uuid.uuid4())),
          'name': 'Tabasco — Ingesta RSS (50 sitios)', 'nodes': list(W.values()),
          'connections': C, 'active': False, 'settings': {'executionOrder': 'v1'},
          'staticData': None, 'pinData': {}, 'meta': {'red': 'tabasco', 'sitios': len(SLUGS)}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(wf, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{OUT} · {len(wf["nodes"])} nodos · {len(SLUGS)} sitios')


DEDUPE_JS = """// Antiduplicado real: el CMS guarda SOURCE_URL y aqui se descartan las notas
// cuya URL de origen ya se publico. Evita gastar el modelo en repetidas.
const res = await this.helpers.httpRequest({
  url: 'https://tabasco-cms.tabascomx.workers.dev/api/articles/meta/sources',
  json: true,
});
const vistos = new Set((res.sources || []).map((s) => String(s).trim()));
return $input.all().filter((it) => {
  const u = String(it.json.sourceUrl || '').trim();
  return u && !vistos.has(u);
});
"""

REPARTO_JS = """// Cada nota se reparte entre 4 sitios en rotacion. Con 7 corridas diarias y
// 12 notas por corrida el techo es ~3.4 notas por sitio al dia.
const SLUGS = %s;
const POR_NOTA = 4;
const corrida = Math.floor(Date.now() / (2 * 3600 * 1000));
const CATEGORIAS = {
  SEGURIDAD: 'POLICÍA', POLICIA: 'POLICÍA', POLITICA: 'POLÍTICA',
  ECONOMIA: 'ECONOMÍA', DEPORTES: 'DEPORTES', CULTURA: 'CULTURA',
  TURISMO: 'TURISMO', NACIONAL: 'NACIONAL', INTERNACIONAL: 'INTERNACIONAL',
  ENTRETENIMIENTO: 'ENTRETENIMIENTO', MUNICIPIOS: 'NACIONAL',
};
const fuentes = $('Limpiar nota').all();
const salida = [];
$input.all().slice(0, 12).forEach((item, i) => {
  const resp = item.json.output || item.json;
  const crudo = (resp && resp.data) ? resp.data : resp;
  const titulo = (crudo.TITULO || crudo.TITULO_PARAFRASEADO || '').trim();
  const cuerpo = (crudo.CONTENIDO || crudo.CONTENIDO_PARAFRASEADO || '').trim();
  if (!titulo || cuerpo.length < 320) return;
  const origen = (fuentes[i] || {}).json || {};
  const destino = [];
  for (let n = 0; n < POR_NOTA; n++) {
    destino.push(SLUGS[(corrida * POR_NOTA + i * POR_NOTA + n) %% SLUGS.length]);
  }
  const cat = (crudo.CATEGORIA || 'NACIONAL').toUpperCase().trim();
  salida.push({ json: { articles: [{
    title: titulo,
    slug: (crudo.SLUG || '').trim() || undefined,
    content: cuerpo,
    excerpt: (crudo.DESCRIPCION || '').slice(0, 300),
    category: CATEGORIAS[cat] || 'NACIONAL',
    author: 'Redacción',
    imageUrl: origen.imageUrl || '',
    sites: destino,
    sourceUrl: origen.sourceUrl || '',
  }] } });
});
return salida;
""" % json.dumps(SLUGS, ensure_ascii=False)


if __name__ == '__main__':
    main()
