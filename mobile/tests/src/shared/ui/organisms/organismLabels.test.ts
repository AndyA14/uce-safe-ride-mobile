import {
  getBoardingToastLabel,
  getCashCodeCardLabel,
  getChartCardLabel,
  getChatBubbleLabel,
  getDigitalCardLabel,
  getDriverCardLabel,
  getLiveBusHeroLabel,
  getNextStopBannerLabel,
  getPaymentSummaryLabel,
  getPermissionIllustrationLabel,
  getPlacesCarouselItemLabel,
  getPushNotificationLabel,
  getRouteCardCompactLabel,
  getSensorTileLabel,
  getTripCardLabel,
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

describe('getTripCardLabel', () => {
  const base = {
    lineLabel: 'N1',
    title: 'Ruta Norte',
    statusLabel: 'A tiempo',
    originStop: 'La Prensa',
    destinationStop: 'UCE · Ciudadela',
    etaMinutes: 6,
  };

  it('resume ruta, estado, paradas y minutos', () => {
    expect(getTripCardLabel(base)).toBe('Ruta N1, Ruta Norte, A tiempo. De La Prensa a UCE · Ciudadela, en 6 minutos.');
  });

  it('usa "minuto" en singular y salta las partes vacías', () => {
    expect(getTripCardLabel({ ...base, statusLabel: ' ', originStop: '', etaMinutes: 1 })).toBe(
      'Ruta N1, Ruta Norte. A UCE · Ciudadela, en 1 minuto.',
    );
  });
});

describe('getDriverCardLabel', () => {
  it('lee nombre, calificación, reseñas, verificado y cada línea del detalle', () => {
    const detail = 'Licencia tipo D\n312 viajes';
    expect(getDriverCardLabel({ name: 'Carlos Patiño', rating: 4.9, reviewCount: 128, verified: true, detail })).toBe(
      'Carlos Patiño, calificación 4.9 de 5, 128 reseñas, conductor verificado. Licencia tipo D. 312 viajes.',
    );
  });

  it('sin calificación válida no la menciona, y usa "1 reseña"', () => {
    expect(getDriverCardLabel({ name: 'Carlos Patiño', rating: NaN, reviewCount: 1, verified: false, detail: '' })).toBe(
      'Carlos Patiño, 1 reseña.',
    );
  });
});

describe('getBoardingToastLabel', () => {
  it('en ok lee título, detalle y contador', () => {
    expect(
      getBoardingToastLabel({
        state: 'ok',
        title: 'María Torres subió al bus',
        detail: 'Asiento 3 · Sistemas de Información',
        boardedCount: 10,
        capacity: 30,
      }),
    ).toBe('María Torres subió al bus. Asiento 3 · Sistemas de Información. 10 de 30 a bordo.');
  });

  it('en error lee título y detalle, sin el guion', () => {
    expect(
      getBoardingToastLabel({ state: 'error', title: 'QR no válido', detail: 'Carnet de otra ruta o reserva vencida' }),
    ).toBe('QR no válido. Carnet de otra ruta o reserva vencida.');
  });
});

describe('partes vacías en las frases', () => {
  it('getNextStopBannerLabel sin nombre ni hora', () => {
    expect(getNextStopBannerLabel({ stopName: '', distance: '350 m', waitingCount: 0, arrivalTime: '  ' })).toBe(
      'Siguiente parada, a 350 m. 0 esperando.',
    );
  });

  it('getRouteCardCompactLabel sin subtítulo', () => {
    expect(getRouteCardCompactLabel({ lineLabel: 'N1', title: 'Ruta Norte', subtitle: '', etaMinutes: 0 })).toBe(
      'Ruta N1, Ruta Norte. Próximo en 0 minutos.',
    );
  });

  it('getLiveBusHeroLabel sin parada ni detalle', () => {
    expect(
      getLiveBusHeroLabel({
        busNumber: '12',
        lineLabel: 'N1',
        etaMinutes: 1,
        stopName: '',
        detail: ' ',
        updatedLabel: 'hace 1 s',
      }),
    ).toBe('En vivo, bus 12, ruta N1. Llega a tu parada en 1 minuto. Actualizado hace 1 s.');
  });

  it('getCashCodeCardLabel sin indicación', () => {
    expect(getCashCodeCardLabel({ code: 'UCE-4821', title: 'Muestra este código al subir', hint: '' })).toBe(
      'Muestra este código al subir: UCE-4821.',
    );
  });

  it('getPaymentSummaryLabel sin detalle ni zona', () => {
    expect(
      getPaymentSummaryLabel({ lineLabel: 'N1', title: 'Ruta Norte', detail: '', zoneLabel: ' ', priceLabel: '$0,60' }),
    ).toBe('Ruta N1, Ruta Norte. $0,60.');
  });

  it('getDigitalCardLabel sin carrera y con un label que ya termina en punto', () => {
    expect(
      getDigitalCardLabel({
        appName: 'Ñan',
        name: 'Andrés Aucancela',
        career: '',
        idLabel: '1750XXXXXX',
        qrLabel: 'Código QR del carnet.',
      }),
    ).toBe('Carnet digital de Ñan. Andrés Aucancela, 1750XXXXXX. Código QR del carnet.');
  });

  it('getSensorTileLabel sin etiqueta', () => {
    expect(getSensorTileLabel({ label: '', value: '18 km/h', offline: false, statusLabel: 'En línea' })).toBe(
      '18 km/h. Estado: En línea.',
    );
  });

  it('getChartCardLabel sin datos no deja un punto suelto', () => {
    expect(getChartCardLabel({ title: 'Viajes', subtitle: 'Esta semana', deltaLabel: '+12%', data: [] })).toBe(
      'Viajes. Esta semana. +12%.',
    );
  });

  it('getChartCardLabel sin subtítulo, con deltaLabel vacío y un valor no finito', () => {
    expect(
      getChartCardLabel({
        title: 'Viajes',
        subtitle: '',
        deltaLabel: '',
        data: [
          { label: 'L', value: 6 },
          { label: 'M', value: NaN },
        ],
      }),
    ).toBe('Viajes. L 6, M sin dato.');
  });
});

describe('getPushNotificationLabel', () => {
  const base = {
    appName: 'Ñan',
    timeLabel: 'ahora',
    title: 'Tu bus llega en 3 min 🚌',
    body: 'El bus 12 de la ruta N1 está cerca de La Prensa.',
  };

  it('lee la app, la hora, el título y el texto, sin duplicar el punto', () => {
    expect(getPushNotificationLabel(base)).toBe(
      'Ñan, ahora. Tu bus llega en 3 min 🚌. El bus 12 de la ruta N1 está cerca de La Prensa.',
    );
  });

  it('salta las partes vacías', () => {
    expect(getPushNotificationLabel({ ...base, timeLabel: ' ', body: '' })).toBe('Ñan. Tu bus llega en 3 min 🚌.');
  });
});

describe('getPlacesCarouselItemLabel', () => {
  it('lee el nombre y el detalle', () => {
    expect(getPlacesCarouselItemLabel({ name: 'Facultad de Ingeniería', detail: '4 min a pie' })).toBe(
      'Facultad de Ingeniería, 4 min a pie.',
    );
  });

  it('salta la parte vacía', () => {
    expect(getPlacesCarouselItemLabel({ name: 'Biblioteca', detail: '  ' })).toBe('Biblioteca.');
    expect(getPlacesCarouselItemLabel({ name: '', detail: '4 min a pie' })).toBe('4 min a pie.');
  });
});

describe('getPermissionIllustrationLabel', () => {
  it('lee el estado solicitar', () => {
    expect(getPermissionIllustrationLabel('location', 'request')).toBe('Permiso de ubicación: pendiente de solicitar.');
  });

  it('lee el estado denegado', () => {
    expect(getPermissionIllustrationLabel('location', 'denied')).toBe('Permiso de ubicación: denegado.');
  });

  it('nombra los 4 permisos', () => {
    expect(getPermissionIllustrationLabel('camera', 'request')).toBe('Permiso de cámara: pendiente de solicitar.');
    expect(getPermissionIllustrationLabel('phone', 'denied')).toBe('Permiso de teléfono: denegado.');
    expect(getPermissionIllustrationLabel('notifications', 'request')).toBe(
      'Permiso de notificaciones: pendiente de solicitar.',
    );
    expect(getPermissionIllustrationLabel('location', 'denied')).toBe('Permiso de ubicación: denegado.');
  });
});

describe('getChatBubbleLabel', () => {
  it('lee el mensaje de la mascota con su nombre', () => {
    expect(getChatBubbleLabel({ author: 'bot', message: '¿A dónde vas hoy?', mascotName: 'Kuntur' })).toBe(
      'Kuntur dice: ¿A dónde vas hoy?',
    );
  });

  it('lee el mensaje del usuario', () => {
    expect(getChatBubbleLabel({ author: 'user', message: 'A la Facultad', mascotName: 'Kuntur' })).toBe(
      'Tú dices: A la Facultad',
    );
  });

  it('sin mensaje deja solo el prefijo, sin dos puntos', () => {
    expect(getChatBubbleLabel({ author: 'bot', message: '  ', mascotName: 'Kuntur' })).toBe('Kuntur dice.');
    expect(getChatBubbleLabel({ author: 'user', message: '', mascotName: 'Kuntur' })).toBe('Tú dices.');
  });
});
