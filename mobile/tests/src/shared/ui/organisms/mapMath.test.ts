import {
  getRegionForCoordinates,
  getRiskZoneColors,
  getShadowRoom,
  scaleShadow,
  splitRoute,
} from '@shared/ui/organisms/mapMath';

const A = { latitude: -0.1, longitude: -78.4 };
const B = { latitude: -0.2, longitude: -78.5 };
const C = { latitude: -0.3, longitude: -78.45 };

describe('getRegionForCoordinates', () => {
  const size = { width: 400, height: 800 };

  it('centra la vista, con aire, y conserva la proporción del mapa', () => {
    const region = getRegionForCoordinates([A, B, C], size);
    expect(region?.latitude).toBeCloseTo(-0.2);
    expect(region?.longitude).toBeCloseTo(-78.45);
    expect(region?.latitudeDelta).toBeCloseTo(0.28);
    expect(region?.longitudeDelta).toBeCloseTo(0.14);
  });

  it('manda el eje que necesita alejarse más', () => {
    const region = getRegionForCoordinates([A, B, C], { width: 800, height: 400 });
    expect(region?.latitudeDelta).toBeCloseTo(0.28);
    expect(region?.longitudeDelta).toBeCloseTo(0.56);
  });

  it('deja las coordenadas en la parte sin tapar', () => {
    const padding = { top: 131, bottom: 352 };
    const region = getRegionForCoordinates([A, B, C], size, padding)!;
    const toY = (latitude: number) =>
      ((region.latitude + region.latitudeDelta / 2 - latitude) / region.latitudeDelta) * size.height;
    // El margen de arriba y el de abajo son iguales, y los dos caen en la parte libre.
    expect(toY(A.latitude)).toBeGreaterThan(padding.top);
    expect(toY(C.latitude)).toBeLessThan(size.height - padding.bottom);
    expect(toY(A.latitude) - padding.top).toBeCloseTo(size.height - padding.bottom - toY(C.latitude));
  });

  it('con la izquierda tapada, las centra en la parte libre a lo ancho', () => {
    const left = 100;
    const region = getRegionForCoordinates([A, B, C], size, { top: 0, bottom: 0, left })!;
    const toX = (longitude: number) => ((longitude - region.longitude) / region.longitudeDelta + 0.5) * size.width;
    const xs = [A, B, C].map(({ longitude }) => toX(longitude));
    expect(Math.min(...xs)).toBeGreaterThan(left);
    expect((Math.min(...xs) + Math.max(...xs)) / 2).toBeCloseTo((left + size.width) / 2);
  });

  it('con una sola coordenada usa la vista mínima', () => {
    const region = getRegionForCoordinates([A], size);
    expect(region).toMatchObject(A);
    expect(region?.longitudeDelta).toBeCloseTo(0.01);
    expect(region?.latitudeDelta).toBeCloseTo(0.02);
  });

  it('sin coordenadas o sin tamaño no hay región', () => {
    expect(getRegionForCoordinates([], size)).toBeUndefined();
    expect(getRegionForCoordinates([A], { width: 0, height: 800 })).toBeUndefined();
  });
});

describe('splitRoute', () => {
  it('los dos tramos comparten el último punto recorrido', () => {
    expect(splitRoute([A, B, C], 2)).toEqual({ done: [A, B], pending: [B, C] });
  });

  it('sin recorrer, o con un solo punto, toda la ruta está pendiente', () => {
    expect(splitRoute([A, B, C], 0)).toEqual({ done: [], pending: [A, B, C] });
    expect(splitRoute([A, B, C], 1)).toEqual({ done: [], pending: [A, B, C] });
  });

  it('con todo recorrido no queda tramo pendiente', () => {
    expect(splitRoute([A, B, C], 3)).toEqual({ done: [A, B, C], pending: [] });
  });

  it('limita un doneCount fuera de rango', () => {
    expect(splitRoute([A, B, C], -1)).toEqual({ done: [], pending: [A, B, C] });
    expect(splitRoute([A, B, C], 9)).toEqual({ done: [A, B, C], pending: [] });
    expect(splitRoute([A, B, C], NaN)).toEqual({ done: [], pending: [A, B, C] });
  });

  it('con menos de 2 puntos no hay líneas', () => {
    expect(splitRoute([A], 1)).toEqual({ done: [], pending: [] });
    expect(splitRoute([], 0)).toEqual({ done: [], pending: [] });
  });
});

describe('getRiskZoneColors', () => {
  it('usa el color del nivel, con relleno al 24 % y borde al 70 %', () => {
    expect(getRiskZoneColors('HIGH')).toEqual({ fill: '#DB26263D', stroke: '#DB2626B3' });
    expect(getRiskZoneColors('MEDIUM')).toEqual({ fill: '#F59E0A3D', stroke: '#F59E0AB3' });
    expect(getRiskZoneColors('LOW')).toEqual({ fill: '#17A34A3D', stroke: '#17A34AB3' });
  });
});

describe('sombras de los marcadores', () => {
  const shadow = [{ offsetX: 0, offsetY: 12, blurRadius: 32, spreadDistance: 0, color: '#000000' }];

  it('escala las medidas y conserva el color', () => {
    expect(scaleShadow(shadow, 0.5)).toEqual([
      { offsetX: 0, offsetY: 6, blurRadius: 16, spreadDistance: 0, color: '#000000' },
    ]);
  });

  it('deja el espacio que la sombra sobresale de la caja', () => {
    expect(getShadowRoom(shadow)).toBe(44);
    expect(getShadowRoom(shadow, 14)).toBe(30);
  });

  it('no deja espacio si la sombra cabe en la caja', () => {
    expect(getShadowRoom(shadow, 50)).toBe(0);
    expect(getShadowRoom([])).toBe(0);
  });
});
