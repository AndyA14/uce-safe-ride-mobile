// Cuánto tapan los controles y el panel de MapPanelTemplate, para encuadrar el mapa en lo que queda libre.
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { useLayout } from '@shared/theme';

import { getMapPanelPadding, type MapPanelPadding } from './mapPanelLayout';

/**
 * Para la prop viewPadding de MapView, con el panel en su altura inicial por defecto.
 * midHeight: la misma que se le pase a MapPanelTemplate.
 */
export function useMapPanelPadding(midHeight?: number): MapPanelPadding {
  const { width, height, shape } = useLayout();
  const insets = useSafeAreaInsets();
  return getMapPanelPadding(width, height, shape, insets.top, midHeight);
}
