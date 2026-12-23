import { getScreenStateConfig } from '@shared/ui/organisms/screenStateConfig';

describe('getScreenStateConfig', () => {
  it.each([
    ['empty', 'ticket', 'primary', 'route'],
    ['error', 'triangle-alert', 'secondary', 'history'],
    ['offline', 'wifi-off', 'secondary', 'history'],
    ['location', 'locate-fixed', 'primary', 'settings'],
  ] as const)('el estado %s usa la ilustración %s, el botón %s y el ícono %s', (state, icon, buttonVariant, buttonIcon) => {
    expect(getScreenStateConfig(state)).toMatchObject({ icon, buttonVariant, buttonIcon });
  });

  it.each([
    ['empty', 'Aún no tienes reservas', 'Reserva tu asiento en una ruta y aparecerá aquí.', 'Ver rutas'],
    ['error', 'No pudimos cargar las rutas', 'Revisa tu conexión e inténtalo otra vez.', 'Reintentar'],
    ['location', 'Activa tu ubicación', 'La usamos para mostrarte el bus y tu parada más cercana.', 'Abrir ajustes'],
  ] as const)('el estado %s trae los textos del Figma', (state, title, message, actionLabel) => {
    expect(getScreenStateConfig(state)).toMatchObject({ title, message, actionLabel });
  });

  it('offline trae los textos del Figma con la hora de savedAt', () => {
    expect(getScreenStateConfig('offline', '06:20')).toMatchObject({
      title: 'Estás sin conexión',
      message: 'Mostramos los horarios guardados a las 06:20.',
      actionLabel: 'Reintentar',
    });
  });

  it('offline sin savedAt muestra el mensaje sin hora', () => {
    expect(getScreenStateConfig('offline').message).toBe('Mostramos los horarios guardados.');
  });

  it('savedAt no cambia el mensaje de los otros estados', () => {
    expect(getScreenStateConfig('empty', '06:20').message).toBe('Reserva tu asiento en una ruta y aparecerá aquí.');
  });
});
