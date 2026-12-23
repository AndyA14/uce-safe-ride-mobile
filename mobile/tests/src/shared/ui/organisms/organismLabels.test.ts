import {
  getCashCodeCardLabel,
  getChartCardLabel,
  getDigitalCardLabel,
  getLiveBusHeroLabel,
  getNextStopBannerLabel,
  getPaymentSummaryLabel,
  getRouteCardCompactLabel,
  getSensorTileLabel,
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

describe('getCashCodeCardLabel', () => {
  it('lee el título, el código y la indicación', () => {
    expect(
      getCashCodeCardLabel({
        code: 'UCE-4821',
        title: 'Muestra este código al subir',
        hint: 'El conductor confirma tu pago desde su app',
      }),
    ).toBe('Muestra este código al subir: UCE-4821. El conductor confirma tu pago desde su app.');
  });
});

describe('getPaymentSummaryLabel', () => {
  it('resume ruta, título, detalle, zona y precio', () => {
    expect(
      getPaymentSummaryLabel({
        lineLabel: 'N1',
        title: 'Ruta Norte · sale 06:30',
        detail: 'La Prensa → UCE Ciudadela · asiento 14',
        zoneLabel: 'Zona 1 · urbano',
        priceLabel: '$0,60',
      }),
    ).toBe('Ruta N1, Ruta Norte · sale 06:30. La Prensa → UCE Ciudadela · asiento 14. Zona 1 · urbano, $0,60.');
  });
});

describe('getDigitalCardLabel', () => {
  it('lee el carnet de la app, el estudiante y el QR al final', () => {
    expect(
      getDigitalCardLabel({
        appName: 'Ñan',
        name: 'Andrés Aucancela',
        career: 'Sistemas de Información',
        idLabel: '1750XXXXXX',
        qrLabel: 'Código QR del carnet',
      }),
    ).toBe('Carnet digital de Ñan. Andrés Aucancela, Sistemas de Información, 1750XXXXXX. Código QR del carnet.');
  });
});

describe('getSensorTileLabel', () => {
  it('lee la etiqueta, el valor y el estado', () => {
    expect(
      getSensorTileLabel({ label: 'Velocidad · Bus 12', value: '18 km/h', offline: false, statusLabel: 'En línea' }),
    ).toBe('Velocidad · Bus 12: 18 km/h. Estado: En línea.');
  });

  it('en offline dice "sin dato" en lugar del valor (en pantalla se ve "—")', () => {
    expect(
      getSensorTileLabel({ label: 'Velocidad · Bus 12', value: '0 km/h', offline: true, statusLabel: 'Sin señal' }),
    ).toBe('Velocidad · Bus 12: sin dato. Estado: Sin señal.');
  });
});

describe('getChartCardLabel', () => {
  const data = [
    { label: 'L', value: 120 },
    { label: 'M', value: 90 },
  ];

  it('lee título, subtítulo, variación y cada barra', () => {
    expect(getChartCardLabel({ title: 'Viajes', subtitle: 'Esta semana', deltaLabel: '+12%', data })).toBe(
      'Viajes. Esta semana. +12%. L 120, M 90.',
    );
  });

  it('sin variación, la omite', () => {
    expect(getChartCardLabel({ title: 'Viajes', subtitle: 'Esta semana', data })).toBe(
      'Viajes. Esta semana. L 120, M 90.',
    );
  });
});
