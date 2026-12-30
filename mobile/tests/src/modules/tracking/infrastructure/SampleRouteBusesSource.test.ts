import { getBusDestination, getBusStatus, type RouteBuses } from '@modules/tracking/domain/routeBuses';
import type { RouteDetail } from '@modules/tracking/domain/routeDetail';
import { buildSampleLiveTrip, SAMPLE_START_METERS } from '@modules/tracking/infrastructure/sampleLiveTrip';
import { SampleRouteBusesSource } from '@modules/tracking/infrastructure/SampleRouteBusesSource';
import { SAMPLE_DETAIL_ROUTE_ID, SampleRouteDetailSource } from '@modules/tracking/infrastructure/SampleRouteDetailSource';
import { formatBusDescription, formatBusName } from '@modules/tracking/presentation/routeBusesFormat';

function watchBuses(routeId: string, traveledMeters = SAMPLE_START_METERS) {
  const stop = jest.fn();
  const liveTripSource = {
    watch: (callback: (trip: ReturnType<typeof buildSampleLiveTrip>) => void) => {
      callback(buildSampleLiveTrip(traveledMeters, 0));
      return stop;
    },
  };
  const callback = jest.fn<void, [RouteBuses | null]>();
  const unwatch = new SampleRouteBusesSource(new SampleRouteDetailSource(liveTripSource)).watch(routeId, callback);
  return { routeBuses: callback.mock.calls[0][0], unwatch, stop };
}

const toTexts = (buses: RouteBuses['toCampus'] = []) =>
  buses.map((bus) => [formatBusName(bus), formatBusDescription(bus), getBusStatus(bus), getBusDestination(bus)]);

describe('SampleRouteBusesSource', () => {
  it('ida: los 4 buses del Figma', () => {
    const { routeBuses } = watchBuses(SAMPLE_DETAIL_ROUTE_ID);
    expect(routeBuses).toMatchObject({ routeName: 'Ruta Norte', campusName: 'UCE' });
    expect(toTexts(routeBuses?.toCampus)).toEqual([
      ['Bus 12 · Carlos Patiño', 'Llega a tu parada en 6 min · 18/30 asientos', 'onRoute', 'driver'],
      ['Bus 4 · Joseph Ponce', 'Sale de Carcelén en 12 min · 0/30', 'departing', 'driver'],
      ['Bus 9 · Petter Rodríguez', 'En la UCE · 30/30 asientos', 'full', 'driver'],
      ['Bus 15 · sale 07:10', '30 asientos libres · Conduce Diego Tipán', undefined, 'routeDetail'],
    ]);
  });

  it('vuelta: solo el Bus 12, con la salida de Paradas de la ruta', () => {
    expect(toTexts(watchBuses(SAMPLE_DETAIL_ROUTE_ID).routeBuses?.fromCampus)).toEqual([
      ['Bus 12 · Carlos Patiño', 'Sale de la UCE 17:30 · 0/30 asientos', 'departing', 'driver'],
    ]);
  });

  it('los minutos del Bus 12 siguen al viaje en vivo', () => {
    const { routeBuses } = watchBuses(SAMPLE_DETAIL_ROUTE_ID, SAMPLE_START_METERS + 900);
    expect(routeBuses?.toCampus[0].situation).toEqual({ kind: 'onRoute', etaMinutes: 3 });
  });

  it('el Bus 12 tiene el mismo estado que en Detalle de ruta y Perfil del conductor', () => {
    const trip = buildSampleLiveTrip(SAMPLE_START_METERS, 0);
    const source = new SampleRouteDetailSource({
      watch: (callback) => {
        callback(trip);
        return () => {};
      },
    });
    const callback = jest.fn<void, [RouteDetail | null]>();
    source.watch(SAMPLE_DETAIL_ROUTE_ID, callback);
    const bus = watchBuses(SAMPLE_DETAIL_ROUTE_ID).routeBuses?.toCampus[0];
    expect(bus && getBusStatus(bus)).toBe(callback.mock.calls[0][0]?.busStatus);
  });

  it('deja de escuchar, y de otra ruta no hay buses', () => {
    const { unwatch, stop } = watchBuses(SAMPLE_DETAIL_ROUTE_ID);
    unwatch();
    expect(stop).toHaveBeenCalledTimes(1);
    expect(watchBuses('sample-ruta-sur').routeBuses).toBeNull();
  });
});
