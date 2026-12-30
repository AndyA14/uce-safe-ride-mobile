// Textos de la lista de rutas. Lógica pura, sin React Native ni el tema, para poder probarla.

/** "Rutas UCE · 2 en servicio". Sin la cantidad (cargando o con error), solo "Rutas UCE". */
export function formatRoutesOverline(count?: number): string {
  return count === undefined ? 'Rutas UCE' : `Rutas UCE · ${count} en servicio`;
}

// Desviación: el Figma no define la lista vacía ni la búsqueda sin resultados. Textos propios.
export const NO_ROUTES_TEXTS = {
  title: 'No hay rutas en servicio',
  message: 'Vuelve a revisar más tarde.',
};

export function getNoResultsTexts(query: string, hasFilters = false): { title: string; message: string } {
  const search = query.trim();
  const title = 'Sin resultados';
  if (!hasFilters) return { title, message: `Ninguna ruta ni parada coincide con «${search}».` };
  return { title, message: `Ninguna ruta coincide con los filtros${search ? ` y «${search}»` : ''}.` };
}
