import { SampleDriverProfileSource } from '@modules/tracking/infrastructure/SampleDriverProfileSource';
import { buildSampleLiveTrip, SAMPLE_START_METERS } from '@modules/tracking/infrastructure/sampleLiveTrip';
import { SAMPLE_DETAIL_ROUTE_ID, SampleRouteDetailSource } from '@modules/tracking/infrastructure/SampleRouteDetailSource';

const trip = buildSampleLiveTrip(SAMPLE_START_METERS, 0);

function createSource() {
  const stop = jest.fn();
  const liveTripSource = {
    watch: (callback: (next: typeof trip) => void) => {
      callback(trip);
      return stop;
    },
  };
  return { source: new SampleDriverProfileSource(new SampleRouteDetailSource(liveTripSource)), stop };
}

describe('SampleDriverProfileSource', () => {
  it('da el conductor del Figma con el mismo viaje de Detalle de ruta, y deja de escuchar', () => {
    const { source, stop } = createSource();
    const callback = jest.fn();
    const unwatch = source.watch(SAMPLE_DETAIL_ROUTE_ID, '12', callback);
    expect(callback).toHaveBeenCalledWith(
      expect.objectContaining({
        name: 'Carlos Patiño',
        averageRating: 4.9,
        reviewCount: 128,
        currentRoute: expect.objectContaining({ busPlate: 'PBX-1234', departureTime: '06:30', trip }),
      }),
    );
    // Como en el Figma: de Carcelén a UCE · Ciudadela, a 6 minutos.
    expect([trip.stops[0].name, trip.stops[trip.stops.length - 1].name, trip.arrival.etaMinutes]).toEqual([
      'Carcelén',
      'UCE · Ciudadela',
      6,
    ]);
    unwatch();
    expect(stop).toHaveBeenCalledTimes(1);
  });

  it.each([
    ['otra ruta', 'sample-ruta-sur', '12'],
    ['otro bus de la misma ruta', SAMPLE_DETAIL_ROUTE_ID, '4'],
  ])('de %s no hay perfil', (_, routeId, busNumber) => {
    const callback = jest.fn();
    createSource().source.watch(routeId, busNumber, callback);
    expect(callback.mock.calls).toEqual([[null]]);
  });
});
