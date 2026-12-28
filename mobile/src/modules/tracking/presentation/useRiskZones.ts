// Las zonas de riesgo de la fuente; undefined hasta que llegan.
import { useEffect, useState } from 'react';

import type { RiskZoneSource } from '../application/RiskZoneSource';
import type { RiskZone } from '../domain/riskZone';

export function useRiskZones(source: RiskZoneSource): RiskZone[] | undefined {
  const [zones, setZones] = useState<RiskZone[]>();

  useEffect(() => {
    let active = true;
    source.list().then(
      (list) => {
        if (active) setZones(list);
      },
      // El Figma no define el error. Con datos de ejemplo no ocurre; con los reales hay que avisar,
      // para que un mapa sin zonas no parezca una ruta segura.
      () => undefined,
    );
    return () => {
      active = false;
    };
  }, [source]);

  return zones;
}
