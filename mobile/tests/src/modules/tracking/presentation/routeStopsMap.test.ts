import type { Coordinate } from '@modules/tracking/domain/liveTrip';
import { getApproachCoordinates } from '@modules/tracking/domain/routeStops';
import {
  buildSampleLiveTrip,
  SAMPLE_MY_STOP_METERS,
  SAMPLE_START_METERS,
} from '@modules/tracking/infrastructure/sampleLiveTrip';
import { BADGE_AIR, BADGE_OFFSET, getStopsMapPadding } from '@modules/tracking/presentation/routeStopsMap';
import { getRegionForCoordinates } from '@shared/ui/organisms/mapMath';

// "Bus 12 en vivo" mide 125,3 con la fuente real; la insignia, 22 de alto.
const BADGE = { width: 126, height: 22 };
const BUS_RADIUS = 36; // el halo del BusMarker de 72
const MINE_RADIUS = 14;

function measure(width: number, height: number, badgeWidth = BADGE.width) {
  const start = buildSampleLiveTrip(SAMPLE_START_METERS, 0);
  const region = getRegionForCoordinates(
    getApproachCoordinates(start.stops),
    { width, height },
    getStopsMapPadding(badgeWidth),
  )!;
  const toPoint = ({ latitude, longitude }: Coordinate) => ({
    x: ((longitude - region.longitude) / region.longitudeDelta + 0.5) * width,
    y: (0.5 - (latitude - region.latitude) / region.latitudeDelta) * height,
  });

  // El bus en todo su recorrido de ejemplo, cada 50 m, hasta la parada.
  const buses = [];
  for (let meters = SAMPLE_START_METERS; meters < SAMPLE_MY_STOP_METERS; meters += 50) {
    buses.push(toPoint(buildSampleLiveTrip(meters, 0).bus.coordinate));
  }
  const mine = toPoint(start.stops.find(({ isMine }) => isMine)!.coordinate);
  buses.push(mine);

  // Del centro del bus al punto más cercano de la insignia, menos el radio del halo.
  const gaps = buses.map(({ x, y }) => {
    const dx = Math.max(x - (BADGE_OFFSET + badgeWidth), BADGE_OFFSET - x, 0);
    const dy = Math.max(y - (BADGE_OFFSET + BADGE.height), BADGE_OFFSET - y, 0);
    return Math.hypot(dx, dy) - BUS_RADIUS;
  });
  return { buses, mine, minGap: Math.min(...gaps) };
}

// Ancho × alto de la tarjeta: 360 y 393 de pantalla, y horizontal en 802 × 360.
const CARDS = [110, 128, 139, 150].flatMap((height) => [[312, height], [345, height]]).concat([[337, 314]]);

describe('encuadre del mapa de Paradas de la ruta', () => {
  it.each(CARDS)('%i × %i: el halo del bus queda a 8 o más de la insignia', (width, height) => {
    expect(measure(width, height).minGap).toBeGreaterThanOrEqual(BADGE_AIR);
  });

  it.each(CARDS)('%i × %i: el bus y la parada del estudiante se ven enteros', (width, height) => {
    const { buses, mine } = measure(width, height);
    const isInside = ({ x, y }: { x: number; y: number }, radius: number) =>
      x >= radius && x <= width - radius && y >= radius && y <= height - radius;
    // El margen de 0,5 es menos de un píxel del halo.
    expect(buses.every((bus) => isInside(bus, BUS_RADIUS - 0.5))).toBe(true);
    expect(isInside(mine, MINE_RADIUS)).toBe(true);
  });

  it('con letra grande la insignia crece y la separación se mantiene', () => {
    expect(measure(312, 110, 153).minGap).toBeGreaterThanOrEqual(BADGE_AIR);
  });

  it('separaciones calculadas', () => {
    const getGaps = (width: number) => [110, 128, 139, 150].map((height) => Math.round(measure(width, height).minGap));
    expect(getGaps(312)).toEqual([54, 55, 55, 56]);
    expect(getGaps(345)).toEqual([71, 71, 72, 72]);
    expect(Math.round(measure(337, 314).minGap)).toBe(98);
  });
});
