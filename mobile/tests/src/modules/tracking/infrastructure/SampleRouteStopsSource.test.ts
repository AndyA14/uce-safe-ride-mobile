import type { LiveTripSource } from '@modules/tracking/application/LiveTripSource';
import {
  buildSampleLiveTrip,
  SAMPLE_MY_STOP_METERS,
  SAMPLE_START_METERS,
} from '@modules/tracking/infrastructure/sampleLiveTrip';
import { SAMPLE_DETAIL_ROUTE_ID } from '@modules/tracking/infrastructure/SampleRouteDetailSource';
import { buildSampleRouteStops, SampleRouteStopsSource } from '@modules/tracking/infrastructure/SampleRouteStopsSource';

const trip = buildSampleLiveTrip(SAMPLE_START_METERS, 0);

describe('buildSampleRouteStops', () => {
  it('hacia la UCE: las 8 paradas del Figma, con sus horas y estados', () => {
    const { toCampus } = buildSampleRouteStops(trip);
    expect(toCampus.stops.map(({ name, time, state }) => [name, time, state])).toEqual([
      ['Carcelén (terminal)', '06:22', 'done'],
      ['Av. Diego de Vásquez', '06:26', 'done'],
      ['Av. América y Mañosca', '06:31', 'done'],
      ['La Prensa', '06:42', 'current'],
      ['El Labrador', '06:45', 'next'],
      ['Av. Universitaria', '06:49', 'next'],
      ['Facultad de Ingeniería', '06:53', 'next'],
      ['UCE · Ciudadela', '06:55', 'last'],
    ]);
  });

  it('los estados no cambian mientras el bus se acerca a la parada', () => {
    const states = (meters: number) =>
      buildSampleRouteStops(buildSampleLiveTrip(meters, 0)).toCampus.stops.map(({ state }) => state);
    expect(states(SAMPLE_MY_STOP_METERS - 1)).toEqual(states(SAMPLE_START_METERS));
  });

  it('desde la UCE: al revés, desde las 17:30 y con los mismos intervalos', () => {
    const { fromCampus } = buildSampleRouteStops(trip);
    expect(fromCampus.stops.map(({ name, time }) => [name, time])).toEqual([
      ['UCE · Ciudadela', '17:30'],
      ['Facultad de Ingeniería', '17:32'],
      ['Av. Universitaria', '17:36'],
      ['El Labrador', '17:40'],
      ['La Prensa', '17:43'],
      ['Av. América y Mañosca', '17:54'],
      ['Av. Diego de Vásquez', '17:59'],
      ['Carcelén (terminal)', '18:03'],
    ]);
  });

  it('coincide con el viaje en vivo: mismas horas, estados y parada del estudiante', () => {
    const { stops } = buildSampleRouteStops(trip).toCampus;
    for (const liveStop of trip.stops) {
      // "Carcelén" aquí lleva "(terminal)", como en el Figma.
      const stop = stops.find(({ name }) => name.startsWith(liveStop.name));
      expect(stop).toMatchObject({ time: liveStop.time, state: liveStop.state, isMine: liveStop.isMine });
    }
  });
});

describe('SampleRouteStopsSource', () => {
  const createSource = () => {
    const stop = jest.fn();
    const watch = jest.fn<() => void, Parameters<LiveTripSource['watch']>>((callback) => {
      callback(trip);
      return stop;
    });
    return { source: new SampleRouteStopsSource({ watch }), watch, stop };
  };

  it('usa el viaje que recibe y deja de escuchar', () => {
    const { source, stop } = createSource();
    const callback = jest.fn();
    const unwatch = source.watch(SAMPLE_DETAIL_ROUTE_ID, callback);
    expect(callback).toHaveBeenCalledWith(expect.objectContaining({ routeName: 'Ruta Norte', trip }));
    unwatch();
    expect(stop).toHaveBeenCalledTimes(1);
  });

  it('de otra ruta no da datos ni escucha el viaje', () => {
    const { source, watch } = createSource();
    const callback = jest.fn();
    source.watch('sample-ruta-sur', callback);
    expect(callback).toHaveBeenCalledWith(null);
    expect(watch).not.toHaveBeenCalled();
  });
});
