import type { DriverProfile } from '@modules/tracking/domain/driverProfile';
import { SampleDriverProfileSource } from '@modules/tracking/infrastructure/SampleDriverProfileSource';
import { SampleLiveTripSource } from '@modules/tracking/infrastructure/SampleLiveTripSource';
import { SAMPLE_DETAIL_ROUTE_ID, SampleRouteDetailSource } from '@modules/tracking/infrastructure/SampleRouteDetailSource';
import {
  formatBusWithPlate,
  formatDriverDetail,
  formatReview,
  formatSeats,
} from '@modules/tracking/presentation/driverProfileFormat';

function getSampleProfile(): DriverProfile {
  const received: (DriverProfile | null)[] = [];
  const source = new SampleDriverProfileSource(new SampleRouteDetailSource(new SampleLiveTripSource()));
  source.watch(SAMPLE_DETAIL_ROUTE_ID, '12', (profile) => received.push(profile))();
  if (!received[0]) throw new Error('La fuente de ejemplo no dio el perfil.');
  return received[0];
}

describe('textos de Perfil del conductor', () => {
  const profile = getSampleProfile();

  it('con los datos de ejemplo son los del Figma', () => {
    expect(formatDriverDetail(profile)).toBe(
      'Licencia tipo D · 6 años en la UCE\n312 viajes · 98% puntual · 0 incidentes',
    );
    expect(profile.recentReview && formatReview(profile.recentReview)).toBe(
      '“Siempre espera en la parada” · Valeria, ayer',
    );
    expect(formatBusWithPlate(profile.currentRoute)).toBe('12 · PBX-1234');
    expect(formatSeats(profile.currentRoute)).toBe('18/30');
  });

  it('usa el singular', () => {
    expect(formatDriverDetail({ ...profile, yearsAtUce: 1, tripCount: 1, incidentCount: 1 })).toBe(
      'Licencia tipo D · 1 año en la UCE\n1 viaje · 98% puntual · 1 incidente',
    );
  });
});
