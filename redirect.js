// zacatecas-news — redirección al CMS real (el panel vive en zacatecas-cms).
// Antes respondía 404 en / y /admin/; ahora cualquier path cae en el CMS.
export default {
  fetch(request) {
    const url = new URL(request.url);
    const destino = 'https://zacatecas-cms.zacatecas-cms.workers.dev' + url.pathname + url.search;
    return new Response(null, {
      status: 301,
      headers: { Location: destino },
    });
  },
};
