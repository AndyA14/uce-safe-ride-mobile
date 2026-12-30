// Textos de Filtrar rutas. Lógica pura, sin React Native ni el tema, para poder probarla.

/** "Ver 2 rutas que coinciden". Sin la cantidad (cargando o con error), "Ver rutas que coinciden". */
export function formatApplyLabel(count?: number): string {
  if (count === undefined) return 'Ver rutas que coinciden';
  // Desviación: el Figma solo define el plural.
  if (count === 0) return 'No hay rutas que coincidan';
  return count === 1 ? 'Ver 1 ruta que coincide' : `Ver ${count} rutas que coinciden`;
}

/** "Facultad de Ingeniería" → "Fac. de Ingeniería", como en el Figma. */
export function formatFaculty(faculty: string): string {
  return faculty.replace(/^Facultad\b/, 'Fac.');
}
