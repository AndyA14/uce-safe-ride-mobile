// Cálculos de las gráficas de SensorTile y ChartCard. Lógica pura: no importa el tema ni componentes.

export type Point = { x: number; y: number };

/**
 * Puntos de la mini-gráfica de SensorTile: normalizados al mínimo y máximo de la serie,
 * repartidos de punta a punta del ancho y dibujados en una banda de `bandHeight` que empieza en `top`
 * (el máximo queda arriba). Con menos de 2 valores, o si todos son iguales, línea plana a media altura.
 */
export function getSparklinePoints(values: number[], width: number, bandHeight: number, top: number): Point[] {
  const min = Math.min(...values);
  const max = Math.max(...values);

  if (values.length < 2 || min === max) {
    const middle = top + bandHeight / 2;
    return [
      { x: 0, y: middle },
      { x: width, y: middle },
    ];
  }

  const step = width / (values.length - 1);
  return values.map((value, index) => ({
    x: index * step,
    y: top + bandHeight * (1 - (value - min) / (max - min)),
  }));
}

/** Los puntos en el formato del atributo `points` de Polyline: "x,y x,y …". */
export function toPolylinePoints(points: Point[]): string {
  return points.map(({ x, y }) => `${x},${y}`).join(' ');
}

/**
 * Altura de cada barra de ChartCard: la de mayor valor mide `maxHeight` y las demás son proporcionales.
 * Nunca menos de `minHeight` (también con valores 0 o negativos, o si todos son 0).
 */
export function getBarHeights(values: number[], maxHeight: number, minHeight: number): number[] {
  const max = Math.max(...values);
  return values.map((value) => (max > 0 ? Math.max(minHeight, (value / max) * maxHeight) : minHeight));
}

/**
 * Barra destacada: `highlightIndex` si llega y está dentro de la serie; si no, la de mayor valor
 * (la primera, si hay empate). Con la serie vacía, -1.
 */
export function getHighlightIndex(values: number[], highlightIndex?: number): number {
  if (highlightIndex !== undefined && highlightIndex >= 0 && highlightIndex < values.length) {
    return highlightIndex;
  }
  if (values.length === 0) return -1;
  return values.indexOf(Math.max(...values));
}
