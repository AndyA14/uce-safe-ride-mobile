import { brand } from '@shared/config/brand';

import appConfig from '../../../../app.config';

describe('Marca de la app', () => {
  it('define el nombre provisional de la app', () => {
    expect(brand.appName).toBe('Ñan');
  });

  it('define el nombre de la mascota según el Figma', () => {
    expect(brand.mascotName).toBe('Kuntur');
  });

  it('usa el mismo nombre en la configuración de Expo', () => {
    expect(appConfig.name).toBe(brand.appName);
  });
});
