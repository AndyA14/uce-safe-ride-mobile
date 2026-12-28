import {
  getDistanceMeters,
  getHeading,
  getPathLength,
  getPositionAlongPath,
  getProgress,
  insertBusInPath,
} from '@modules/tracking/domain/routeGeometry';

// Una esquina: 1 grado al este y 1 grado al norte. Un grado son unos 111,2 km.
const A = { latitude: 0, longitude: 0 };
const B = { latitude: 0, longitude: 1 };
const C = { latitude: 1, longitude: 1 };
const PATH = [A, B, C];
const DEGREE = 111_194.93;

describe('distancias y rumbo', () => {
  it('mide un tramo y el trazado entero', () => {
    expect(getDistanceMeters(A, B)).toBeCloseTo(DEGREE, 0);
    expect(getDistanceMeters(A, A)).toBe(0);
    expect(getPathLength(PATH)).toBeCloseTo(DEGREE * 2, 0);
    expect(getPathLength([A])).toBe(0);
  });

  it('el rumbo va desde el norte en sentido horario', () => {
    expect(getHeading(B, C)).toBeCloseTo(0);
    expect(getHeading(A, B)).toBeCloseTo(90);
    expect(getHeading(C, B)).toBeCloseTo(180);
    expect(getHeading(B, A)).toBeCloseTo(270);
  });
});

describe('getPositionAlongPath', () => {
  it('da el punto y el rumbo del tramo donde cae', () => {
    const first = getPositionAlongPath(PATH, DEGREE / 2);
    expect(first.coordinate.longitude).toBeCloseTo(0.5);
    expect(first.heading).toBeCloseTo(90);

    const second = getPositionAlongPath(PATH, DEGREE * 1.25);
    expect(second.coordinate.longitude).toBeCloseTo(1);
    expect(second.coordinate.latitude).toBeCloseTo(0.25);
    expect(second.heading).toBeCloseTo(0);
  });

  it('fuera del trazado se queda en el inicio o en el final', () => {
    expect(getPositionAlongPath(PATH, -10).coordinate).toEqual(A);
    expect(getPositionAlongPath(PATH, DEGREE * 5).coordinate).toEqual(C);
  });

  it('con un solo punto no hay rumbo, y sin puntos falla', () => {
    expect(getPositionAlongPath([A], 10)).toEqual({ coordinate: A });
    expect(() => getPositionAlongPath([], 0)).toThrow();
  });
});

describe('getProgress', () => {
  it('va de 0 a 1', () => {
    expect(getProgress(240, 345)).toBeCloseTo(0.6957, 4);
    expect(getProgress(-5, 100)).toBe(0);
    expect(getProgress(200, 100)).toBe(1);
    expect(getProgress(0, 0)).toBe(1);
  });
});

describe('insertBusInPath', () => {
  it('pone el bus en el tramo más cercano', () => {
    const inFirst = { latitude: 0.01, longitude: 0.5 };
    expect(insertBusInPath(PATH, inFirst)).toEqual({ coordinates: [A, inFirst, B, C], doneCount: 2 });
    const inSecond = { latitude: 0.5, longitude: 1.01 };
    expect(insertBusInPath(PATH, inSecond)).toEqual({ coordinates: [A, B, inSecond, C], doneCount: 3 });
  });

  it('sin una línea no hay tramo recorrido', () => {
    expect(insertBusInPath([A], B)).toEqual({ coordinates: [A], doneCount: 0 });
  });
});
