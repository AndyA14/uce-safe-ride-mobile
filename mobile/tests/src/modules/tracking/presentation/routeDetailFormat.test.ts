import type { RouteDetail } from '@modules/tracking/domain/routeDetail';
import { SampleLiveTripSource } from '@modules/tracking/infrastructure/SampleLiveTripSource';
import { SAMPLE_DETAIL_ROUTE_ID, SampleRouteDetailSource } from '@modules/tracking/infrastructure/SampleRouteDetailSource';
import {
  formatReserveLabel,
  formatRouteStopDetail,
  formatRouteTitle,
  getRouteFacts,
  getStopsLabel,
} from '@modules/tracking/presentation/routeDetailFormat';

function getSampleDetail(): RouteDetail {
  let detail: RouteDetail | null = null;
  const stop = new SampleRouteDetailSource(new SampleLiveTripSource()).watch(SAMPLE_DETAIL_ROUTE_ID, (next) => {
    detail = next;
  });
  stop();
  if (!detail) throw new Error('La fuente de ejemplo no dio el detalle.');
  return detail;
}

describe('textos de Detalle de ruta con los datos de ejemplo', () => {
  const detail = getSampleDetail();

  it('título, datos y botón son los del Figma', () => {
    const { duration, seats, bus } = getRouteFacts(detail);
    expect(formatRouteTitle(detail)).toBe('Ruta Norte → UCE');
    expect([duration.label, seats.label, bus.label]).toEqual(['25 min', '18/30', 'Bus 12 · PBX-1234']);
    expect(formatReserveLabel(detail.seatToReserve)).toBe('Reservar asiento 14');
  });

  it('el lector de pantalla dice qué es cada dato', () => {
    const { duration, seats, bus } = getRouteFacts(detail);
    expect(duration.accessibilityLabel).toBe('Dura 25 minutos');
    expect(seats.accessibilityLabel).toBe('18 de 30 asientos ocupados');
    expect(bus.accessibilityLabel).toBe('Bus 12, placa PBX-1234');
  });

  it('solo la parada actual lleva detalle, como en el Figma', () => {
    const { stops, arrival } = detail.trip;
    expect(stops.map((stop) => formatRouteStopDetail(stop, arrival.etaMinutes))).toEqual([
      undefined,
      undefined,
      'Tu parada · en 6 min',
      undefined,
      undefined,
    ]);
  });

  it('si la actual no es la del estudiante, no dice los minutos', () => {
    expect(formatRouteStopDetail({ state: 'current', time: '06:31', isMine: false }, 9)).toBeUndefined();
  });
});

describe('getStopsLabel', () => {
  it('lee las paradas en orden, con el detalle solo en la actual', () => {
    const stops = [
      { name: 'Carcelén', state: 'done' as const, time: '06:22', isMine: false },
      { name: 'La Prensa', state: 'current' as const, time: '06:42', isMine: true },
    ];
    expect(getStopsLabel(stops, 6)).toBe('Recorrido: Carcelén, 06:22; La Prensa, Tu parada · en 6 min, 06:42');
  });
});
