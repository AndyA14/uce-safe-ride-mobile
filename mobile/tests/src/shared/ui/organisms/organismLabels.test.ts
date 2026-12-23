import {
  getLiveBusHeroLabel,
  getNextStopBannerLabel,
  getRouteCardCompactLabel,
} from '@shared/ui/organisms/organismLabels';

describe('getNextStopBannerLabel', () => {
  it('resume parada, distancia, personas esperando y llegada', () => {
    expect(
      getNextStopBannerLabel({ stopName: 'El Ejido', distance: '350 m', waitingCount: 4, arrivalTime: '06:42' }),
    ).toBe('Siguiente parada: El Ejido, a 350 m. 4 esperando, llegada 06:42.');
  });
});

describe('getRouteCardCompactLabel', () => {
  const base = { lineLabel: 'N1', title: 'Ruta Norte', subtitle: 'Usada 14 veces este mes', etaMinutes: 5 };

  it('resume la ruta y dice si es favorita', () => {
    expect(getRouteCardCompactLabel({ ...base, isFavorite: true })).toBe(
      'Ruta N1, Ruta Norte, favorita. Usada 14 veces este mes. Próximo en 5 minutos.',
    );
  });

  it('no dice "favorita" si no lo es, y usa "minuto" en singular', () => {
    expect(getRouteCardCompactLabel({ ...base, etaMinutes: 1 })).toBe(
      'Ruta N1, Ruta Norte. Usada 14 veces este mes. Próximo en 1 minuto.',
    );
  });
});

describe('getLiveBusHeroLabel', () => {
  it('resume bus, ruta, minutos, parada, detalle y actualización', () => {
    expect(
      getLiveBusHeroLabel({
        busNumber: '12',
        lineLabel: 'N1',
        etaMinutes: 6,
        stopName: 'El Ejido',
        detail: 'Sal de casa a las 06:20 · caminas 4 min',
        updatedLabel: 'hace 1 s',
      }),
    ).toBe(
      'En vivo, bus 12, ruta N1. Llega a tu parada, El Ejido, en 6 minutos. ' +
        'Sal de casa a las 06:20 · caminas 4 min. Actualizado hace 1 s.',
    );
  });
});
