import type { RiskLevel, RiskZone } from '@modules/tracking/domain/riskZone';
import { getRouteDistanceToZone, routeCrossesHighRiskZone } from '@modules/tracking/domain/riskZoneRoute';
import { getDistanceToPath } from '@modules/tracking/domain/routeGeometry';
import { SAMPLE_RISK_ZONES, SampleRiskZoneSource } from '@modules/tracking/infrastructure/SampleRiskZoneSource';
import { buildSampleLiveTrip } from '@modules/tracking/infrastructure/sampleLiveTrip';

// Una ruta de 1 grado al este por el ecuador. 0,01 grados son unos 1112 m.
const PATH = [
  { latitude: 0, longitude: 0 },
  { latitude: 0, longitude: 1 },
];
const zone = (level: RiskLevel, latitude: number, radiusMeters: number): RiskZone => ({
  id: `${level}-${latitude}`,
  name: 'Zona',
  center: { latitude, longitude: 0.5 },
  radiusMeters,
  level,
});

describe('getDistanceToPath', () => {
  it('mide al punto más cercano del trazado, no a sus extremos', () => {
    expect(getDistanceToPath({ latitude: 0.01, longitude: 0.5 }, PATH)).toBeCloseTo(1111.95, 1);
  });

  it('con un solo punto mide a ese punto, y sin puntos es infinita', () => {
    expect(getDistanceToPath({ latitude: 0.01, longitude: 0 }, [PATH[0]])).toBeCloseTo(1111.95, 1);
    expect(getDistanceToPath(PATH[0], [])).toBe(Infinity);
  });
});

describe('getRouteDistanceToZone', () => {
  it('mide hasta el borde de la zona', () => {
    expect(getRouteDistanceToZone(PATH, zone('LOW', 0.01, 500))).toBeCloseTo(611.95, 1);
  });

  it('es 0 si la ruta la cruza, aunque no pase por el centro', () => {
    expect(getRouteDistanceToZone(PATH, zone('LOW', 0.01, 1200))).toBe(0);
  });
});

describe('routeCrossesHighRiskZone', () => {
  it('solo cuenta las zonas altas que la ruta cruza', () => {
    expect(routeCrossesHighRiskZone(PATH, [zone('HIGH', 0.01, 1200)])).toBe(true);
    expect(routeCrossesHighRiskZone(PATH, [zone('HIGH', 0.01, 500)])).toBe(false);
    expect(routeCrossesHighRiskZone(PATH, [zone('MEDIUM', 0, 1200), zone('LOW', 0, 1200)])).toBe(false);
  });

  it('sin zonas o sin ruta no hay cruce', () => {
    expect(routeCrossesHighRiskZone(PATH, [])).toBe(false);
    expect(routeCrossesHighRiskZone([], [zone('HIGH', 0, 1200)])).toBe(false);
  });
});

describe('zonas de ejemplo', () => {
  const { path } = buildSampleLiveTrip(0, 0).route;

  it('hay una de cada nivel, con radios que el backend acepta', async () => {
    const zones = await new SampleRiskZoneSource().list();
    expect(zones.map(({ level }) => level)).toEqual(['HIGH', 'MEDIUM', 'LOW']);
    expect(zones.every(({ radiusMeters }) => radiusMeters >= 50 && radiusMeters <= 5000)).toBe(true);
  });

  it('solo la alta cruza la ruta; las otras quedan a menos de 1 km', () => {
    const [high, medium, low] = SAMPLE_RISK_ZONES.map((item) => getRouteDistanceToZone(path, item));
    expect(high).toBe(0);
    for (const distance of [medium, low]) {
      expect(distance).toBeGreaterThan(0);
      expect(distance).toBeLessThan(1000);
    }
    expect(routeCrossesHighRiskZone(path, SAMPLE_RISK_ZONES)).toBe(true);
  });
});
