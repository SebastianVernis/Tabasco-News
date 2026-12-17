// src/config.js — red Tabasco (19 sitios, una sola D1)

export const DEBUG = false;
export const log = DEBUG ? console.log.bind(console) : () => {};
export const error = DEBUG ? console.error.bind(console) : () => {};
export const warn = DEBUG ? console.warn.bind(console) : () => {};

export const LOG_PREFIXES = {
  FB: '[FB]', RSS: '[RSS INGEST]', CRON: '[CRON]',
  CACHE: '[CACHE]', AUTH: '[Auth]', DB: '[DB]',
};

// CORS derivado: cada sitio es su propio proyecto de Pages.
export const ALLOWED_ORIGINS = [
  'https://noticiestabasco.tabascomx.workers.dev',
  'https://villahermosahoy.tabascomx.workers.dev',
  'https://cunduacanhoy.tabascomx.workers.dev',
  'https://comalcalcoinforma.tabascomx.workers.dev',
  'https://cardenashoy.tabascomx.workers.dev',
  'https://paraisosur.tabascomx.workers.dev',
  'https://nacajucadigital.tabascomx.workers.dev',
  'https://jalpamendezhoy.tabascomx.workers.dev',
  'https://teapainforma.tabascomx.workers.dev',
  'https://tacotalpaviva.tabascomx.workers.dev',
  'https://balancanhoy.tabascomx.workers.dev',
  'https://emilzaphoy.tabascomx.workers.dev',
  'https://huimanguillonoticias.tabascomx.workers.dev',
  'https://jonutavoz.tabascomx.workers.dev',
  'https://centlainforma.tabascomx.workers.dev',
  'https://jalapahoy.tabascomx.workers.dev',
  'https://tenosiquealdia.tabascomx.workers.dev',
  'https://macuspanahoy.tabascomx.workers.dev',
  'https://memesoposicion.tabascomx.workers.dev',
  'https://tabasco-cms.tabascomx.workers.dev',
];

// SITIOS_LIST — 18 sitios de NOTICIAS (memesoposicion excluido de la ingesta)
export const SITIOS_LIST = [
  'noticiestabasco',
  'villahermosahoy',
  'cunduacanhoy',
  'comalcalcoinforma',
  'cardenashoy',
  'paraisosur',
  'nacajucadigital',
  'jalpamendezhoy',
  'teapainforma',
  'tacotalpaviva',
  'balancanhoy',
  'emilzaphoy',
  'huimanguillonoticias',
  'jonutavoz',
  'centlainforma',
  'jalapahoy',
  'tenosiquealdia',
  'macuspanahoy',
];

// SITIOS_LIST_COMPLETO — incluye memesoposicion (solo asignación manual /bulk y admin)
export const SITIOS_LIST_COMPLETO = [
  'noticiestabasco',
  'villahermosahoy',
  'cunduacanhoy',
  'comalcalcoinforma',
  'cardenashoy',
  'paraisosur',
  'nacajucadigital',
  'jalpamendezhoy',
  'teapainforma',
  'tacotalpaviva',
  'balancanhoy',
  'emilzaphoy',
  'huimanguillonoticias',
  'jonutavoz',
  'centlainforma',
  'jalapahoy',
  'tenosiquealdia',
  'macuspanahoy',
  'memesoposicion',
];

export const ADMIN_UI_URL = 'https://tabasco-cms.tabascomx.workers.dev/admin';

export const SITE_DOMAIN_MAP = {
  noticiestabasco: 'https://noticiestabasco.tabascomx.workers.dev',
  villahermosahoy: 'https://villahermosahoy.tabascomx.workers.dev',
  cunduacanhoy: 'https://cunduacanhoy.tabascomx.workers.dev',
  comalcalcoinforma: 'https://comalcalcoinforma.tabascomx.workers.dev',
  cardenashoy: 'https://cardenashoy.tabascomx.workers.dev',
  paraisosur: 'https://paraisosur.tabascomx.workers.dev',
  nacajucadigital: 'https://nacajucadigital.tabascomx.workers.dev',
  jalpamendezhoy: 'https://jalpamendezhoy.tabascomx.workers.dev',
  teapainforma: 'https://teapainforma.tabascomx.workers.dev',
  tacotalpaviva: 'https://tacotalpaviva.tabascomx.workers.dev',
  balancanhoy: 'https://balancanhoy.tabascomx.workers.dev',
  emilzaphoy: 'https://emilzaphoy.tabascomx.workers.dev',
  huimanguillonoticias: 'https://huimanguillonoticias.tabascomx.workers.dev',
  jonutavoz: 'https://jonutavoz.tabascomx.workers.dev',
  centlainforma: 'https://centlainforma.tabascomx.workers.dev',
  jalapahoy: 'https://jalapahoy.tabascomx.workers.dev',
  tenosiquealdia: 'https://tenosiquealdia.tabascomx.workers.dev',
  macuspanahoy: 'https://macuspanahoy.tabascomx.workers.dev',
  memesoposicion: 'https://memesoposicion.tabascomx.workers.dev',
};

export const SITES_CONFIG = {
  noticiestabasco: { nombre: "Noticias Tabasco", tagline: "El estado entero, cada hora", dominio: 'https://noticiestabasco.tabascomx.workers.dev' },
  villahermosahoy: { nombre: "Villahermosa Hoy", tagline: "El corazón de Villahermosa", dominio: 'https://villahermosahoy.tabascomx.workers.dev' },
  cunduacanhoy: { nombre: "Cunduacán Hoy", tagline: "La tierra del cacao, sin filtros", dominio: 'https://cunduacanhoy.tabascomx.workers.dev' },
  comalcalcoinforma: { nombre: "Comalcalco Informa", tagline: "El cacao y la costa, al día", dominio: 'https://comalcalcoinforma.tabascomx.workers.dev' },
  cardenashoy: { nombre: "Cárdenas Hoy", tagline: "La ciudad petrolera, de frente", dominio: 'https://cardenashoy.tabascomx.workers.dev' },
  paraisosur: { nombre: "Paraíso Sur", tagline: "El mar y el puerto, siempre a tiempo", dominio: 'https://paraisosur.tabascomx.workers.dev' },
  nacajucadigital: { nombre: "Nacajuca Digital", tagline: "La voz de la Chontalpa profunda", dominio: 'https://nacajucadigital.tabascomx.workers.dev' },
  jalpamendezhoy: { nombre: "Jalpa Méndez Hoy", tagline: "El municipio que también informa", dominio: 'https://jalpamendezhoy.tabascomx.workers.dev' },
  teapainforma: { nombre: "Teapa Informa", tagline: "La sierra tabasqueña, municipio a municipio", dominio: 'https://teapainforma.tabascomx.workers.dev' },
  tacotalpaviva: { nombre: "Tacotalpa Viva", tagline: "La sierra viva, entre ríos", dominio: 'https://tacotalpaviva.tabascomx.workers.dev' },
  balancanhoy: { nombre: "Balancán Hoy", tagline: "La puerta del oriente tabasqueño", dominio: 'https://balancanhoy.tabascomx.workers.dev' },
  emilzaphoy: { nombre: "Emiliano Zapata", tagline: "El llano y el río, sin adornos", dominio: 'https://emilzaphoy.tabascomx.workers.dev' },
  huimanguillonoticias: { nombre: "Huimanguillo Noticias", tagline: "La tierra grande, informada", dominio: 'https://huimanguillonoticias.tabascomx.workers.dev' },
  jonutavoz: { nombre: "Jonuta Voz", tagline: "El río cuenta su historia", dominio: 'https://jonutavoz.tabascomx.workers.dev' },
  centlainforma: { nombre: "Centla Informa", tagline: "Donde nace el Tabasco", dominio: 'https://centlainforma.tabascomx.workers.dev' },
  jalapahoy: { nombre: "Jalapa Hoy", tagline: "La sierra del cacao, al día", dominio: 'https://jalapahoy.tabascomx.workers.dev' },
  tenosiquealdia: { nombre: "Tenosique al Día", tagline: "La frontera del Usumacinta", dominio: 'https://tenosiquealdia.tabascomx.workers.dev' },
  macuspanahoy: { nombre: "Macuspana Hoy", tagline: "El petróleo y el río, al día", dominio: 'https://macuspanahoy.tabascomx.workers.dev' },
  memesoposicion: { nombre: "Memes de Oposición", tagline: "El humor que sí molesta al poder", dominio: 'https://memesoposicion.tabascomx.workers.dev' },
};
