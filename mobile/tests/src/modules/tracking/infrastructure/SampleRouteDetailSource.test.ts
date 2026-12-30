import type { LiveTripSource } from '@modules/tracking/application/LiveTripSource';
import { buildSampleLiveTrip } from '@modules/tracking/infrastructure/sampleLiveTrip';
import { SAMPLE_DETAIL_ROUTE_ID, SampleRouteDetailSource } from '@modules/tracking/infrastructure/SampleRouteDetailSource';
import { SAMPLE_ROUTES } from '@modules/transit/infrastructure/SampleRouteListSource';

const trip = buildSampleLiveTrip(0, 0);

function createSource() {
  const stop = jest.fn();
  const watch = jest.fn<() => void, Parameters<LiveTripSource['watch']>>((callback) => {
    callback(trip);
    return stop;
  });
  return { source: new SampleRouteDetailSource({ watch }), watch, stop };
}

describe('SampleRouteDetailSource', () => {
  it('une el viaje que recibe con los datos de Ruta Norte, y deja de escuchar', () => {
    const { source, stop } = createSource();
    const callback = jest.fn();
    const unwatch = source.watch(SAMPLE_DETAIL_ROUTE_ID, callback);
    expect(callback).toHaveBeenCalledWith(expect.objectContaining({ routeName: 'Ruta Norte', busPlate: 'PBX-1234', tripStatus: 'inProgress', busStatus: 'onRoute', trip }));
    unwatch();
    expect(stop).toHaveBeenCalledTimes(1);
  });

  it('de otra ruta no da detalle ni escucha el viaje', () => {
    const { source, watch } = createSource();
    const callback = jest.fn();
    source.watch('sample-ruta-sur', callback);
    expect(callback).toHaveBeenCalledWith(null);
    expect(watch).not.toHaveBeenCalled();
  });

  it('coincide con Ruta Norte de "Todas activas": id, línea, asientos, salida y bus', () => {
    const { source } = createSource();
    const north = SAMPLE_ROUTES.find(({ name }) => name === 'Ruta Norte');
    source.watch(north?.id ?? '', (detail) => {
      expect(detail).toMatchObject({
        routeName: north?.name,
        departureTime: north?.departureTime,
        seatsTaken: north?.seatsTaken,
        seatsTotal: north?.seatsTotal,
        trip: { busNumber: north?.busNumber, route: { line: north?.line, label: north?.lineCode } },
      });
    });
    expect.assertions(1);
  });
});
