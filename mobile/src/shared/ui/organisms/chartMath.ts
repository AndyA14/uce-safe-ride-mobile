// Cálculos de las gráficas de SensorTile y ChartCard. Lógica pura: no importa el tema ni componentes.

export type Point = { x: number; y: number };

/**
 * Puntos de la mini-gráfica de SensorTile: normalizados al mínimo y máximo de la serie,
 * repartidos de punta a punta del ancho y dibujados en una banda de `bandHeight` que empieza en `top`
 * (el máximo queda arriba). Los valores no finitos (NaN, Infinity) se ignoran. Si quedan menos de 2,
 * o si todos son iguales, línea plana a media altura.
 */
export function getSparklinePoints(values: number[], width: number, bandHeight: number, top: number): Point[] {
  const finite = values.filter(Number.isFinite);
  const min = Math.min(...finite);
  const max = Math.max(...finite);

  if (finite.length < 2 || min === max) {
    const middle = top + bandHeight / 2;
    return [
      { x: 0, y: middle },
      { x: width, y: middle },
    ];
  }

  const step = width / (finite.length - 1);
  return finite.map((value, index) => ({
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
 * Los valores no finitos cuentan como 0 y no participan en el máximo.
 */
export function getBarHeights(values: number[], maxHeight: number, minHeight: number): number[] {
  const finite = values.filter(Number.isFinite);
  const max = finite.length > 0 ? Math.max(...finite) : 0;
  return values.map((value) =>
    Number.isFinite(value) && max > 0 ? Math.max(minHeight, (value / max) * maxHeight) : minHeight,
  );
}

/**
 * Barra destacada: `highlightIndex` si es un entero dentro de la serie; si no, la de mayor valor
 * (la primera, si hay empate), sin contar los valores no finitos. Si no hay ninguno, -1.
 */
export function getHighlightIndex(values: number[], highlightIndex?: number): number {
  if (
    highlightIndex !== undefined &&
    Number.isInteger(highlightIndex) &&
    highlightIndex >= 0 &&
    highlightIndex < values.length
  ) {
    return highlightIndex;
  }

  let best = -1;
  values.forEach((value, index) => {
    if (Number.isFinite(value) && (best === -1 || value > values[best])) best = index;
  });
  return best;
}
