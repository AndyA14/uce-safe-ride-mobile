// Plantilla "Lista con filtros" del Figma (página Plantillas, marco 390 × 844).
// Bloques: título + acción, buscador, chips o segmentado (opcional), lista virtualizada y BottomNav.
// Solo distribuye: cada bloque llega armado por props.
import type { ReactNode } from 'react';
import { View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout } from '@shared/theme';

import { LandscapeColumns } from './LandscapeColumns';
import { Screen } from './Screen';
import { getSafeTop } from './screenLayout';
import { TemplateBottomNav } from './TemplateBottomNav';

export type ListTemplateProps = {
  /** Bloque 1: título y acción. */
  header: ReactNode;
  /** Bloque 2: buscador. */
  search: ReactNode;
  /** Bloque 3: chips o segmentado. Hay pantallas sin filtros. */
  filters?: ReactNode;
  /**
   * Bloque 4: lista virtualizada. Debe ser un FlatList o SectionList, que ya desplaza:
   * la plantilla no la envuelve en un ScrollView. Llega hasta la BottomNav: usa FadingList, que deja 16 al final
   * y desvanece el corte.
   */
  list: ReactNode;
  /** Bloque 5: barra inferior, fija abajo. */
  bottomNav: ReactNode;
};

// Medidas del Figma (prototipo Estudiante / Rutas · Todas activas). Las que coinciden con un token lo usan.
const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24: bloques de 342 en 390
const BLOCK_GAP = spacing.lg; // 16: entre título, buscador y segmentado
const LIST_PADDING_TOP = spacing.lg; // 16: del segmentado a la lista

export function ListTemplate({ header, search, filters, list, bottomNav }: ListTemplateProps) {
  const { isPortrait, isLandscape } = useLayout();
  const insets = useSafeAreaInsets();

  // En vertical y cuadrada, título, buscador y filtros quedan fijos (no desplazan).
  const controlsStyle: ViewStyle = {
    paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
    gap: BLOCK_GAP,
  };

  // La lista no va dentro de un ScrollView: quien usa la plantilla pasa un FlatList
  // o SectionList (la lista virtualizada del Figma), que ya desplaza. Un ScrollView
  // alrededor anularía la virtualización.
  const listStyle: ViewStyle = {
    flex: 1,
    paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
  };

  // No está en el Figma: en horizontal va en dos columnas, izquierda título, buscador y filtros y derecha la lista.
  if (isLandscape) {
    return (
      <LandscapeColumns
        controls={
          <>
            {header}
            {search}
            {filters}
          </>
        }
        content={list}
        bottomNav={bottomNav}
      />
    );
  }

  // Vertical y cuadrada: una columna, como el Figma.
  // Desviación, solo en vertical y como en DashboardTemplate: el título no empieza a 54 sino en el área segura real
  // (getSafeTop), y la lista llega hasta la BottomNav. Sin eso, las 2 tarjetas del Figma no caben en 360 × 800 con
  // barra de 3 botones. En 1:1 sigue a 54.
  return (
    <Screen topPadding={isPortrait ? getSafeTop(insets.top) : undefined}>
      <View style={controlsStyle}>
        {header}
        {search}
        {filters}
      </View>
      <View style={[listStyle, { paddingTop: LIST_PADDING_TOP }]}>{list}</View>
      <TemplateBottomNav topGap={0}>{bottomNav}</TemplateBottomNav>
    </Screen>
  );
}
