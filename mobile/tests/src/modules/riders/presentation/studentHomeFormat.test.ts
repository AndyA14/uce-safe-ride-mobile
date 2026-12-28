import { SAMPLE_STUDENT_HOME } from '@modules/riders/infrastructure/SampleStudentHomeSource';
import {
  formatDeparture,
  formatGreeting,
  formatStopDetail,
  getNotificationsLabel,
} from '@modules/riders/presentation/studentHomeFormat';
import { SAMPLE_NEARBY_STOPS } from '@modules/transit/infrastructure/SampleNearbyStopSource';

describe('textos de la pantalla de inicio', () => {
  it('los datos de ejemplo dan los textos del Figma', () => {
    expect(formatGreeting(6, SAMPLE_STUDENT_HOME.firstName)).toBe('Buenos días, Andrés');
    expect(formatDeparture(SAMPLE_STUDENT_HOME.departure)).toBe('Sal de casa a las 06:20 · caminas 4 min');
    expect(
      SAMPLE_NEARBY_STOPS.map((stop) => [stop.name, formatStopDetail(stop, SAMPLE_STUDENT_HOME.destinationStopId)]),
    ).toEqual([
      ['El Ejido', '4 min a pie'],
      ['Ciudadela UCE', 'Tu destino'],
      ['6 de Diciembre', '9 min a pie'],
    ]);
  });

  it('sin nombre, el saludo va solo', () => {
    expect(formatGreeting(15, ' ')).toBe('Buenas tardes');
  });

  it('sin destino, todas las paradas dicen los minutos a pie', () => {
    expect(formatStopDetail({ id: 'a', walkMinutes: 6 })).toBe('6 min a pie');
  });

  it('la etiqueta de la campana dice si hay notificaciones nuevas', () => {
    expect(getNotificationsLabel(true)).toBe('Notificaciones, hay nuevas');
    expect(getNotificationsLabel(false)).toBe('Notificaciones');
  });
});
