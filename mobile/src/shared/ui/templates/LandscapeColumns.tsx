// Pieza interna de ListTemplate y DashboardTemplate: en horizontal, controles a la izquierda y contenido a la derecha.
// No está en el Figma, que solo define vertical. No se exporta en index.ts.
import type { ReactNode } from 'react';
import { ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing } from '@shared/theme';

import { Screen } from './Screen';
import { getLandscapeTop } from './screenLayout';
import { TemplateBottomNav } from './TemplateBottomNav';

type LandscapeColumnsProps = {
  /** Título, buscador, segmentado… Uno debajo de otro. */
  controls: ReactNode;
  /** Ya desplaza por su cuenta (FadingList o FadingScroll) y llega hasta la BottomNav. */
  content: ReactNode;
  bottomNav: ReactNode;
};

const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24
const CONTROLS_GAP = spacing.lg; // 16
const COLUMNS_GAP = spacing.xl; // 24
// Las tarjetas no se estiran más que en vertical (345); lo que sobra es para los controles.
const CONTENT_MAX_WIDTH = 345;
// Ancho de partida de cada columna; lo que sobra se reparte. En los controles caben el título (233) y el texto del
// buscador con su burbuja (270). En el contenido, la primera fila de una TripCard en una línea (246 + 40).
const CONTROLS_BASIS = 270;
const CONTENT_BASIS = 298;

export function LandscapeColumns({ controls, content, bottomNav }: LandscapeColumnsProps) {
  const insets = useSafeAreaInsets();

  return (
    // El contenido empieza justo bajo la barra de estado, no a 54: en un teléfono de 360 de alto cada dp cuenta.
    // Margen seguro lateral: los botones del sistema o la cámara quedan a los lados.
    <Screen
      fullWidth
      topPadding={getLandscapeTop(insets.top)}
      style={{ paddingLeft: insets.left, paddingRight: insets.right }}
    >
      <View
        style={{ flex: 1, flexDirection: 'row', paddingHorizontal: CONTENT_PADDING_HORIZONTAL, gap: COLUMNS_GAP }}
      >
        {/* Los controles desplazan para no cortarse en pantallas bajas. */}
        <View style={{ flexGrow: 1, flexShrink: 1, flexBasis: CONTROLS_BASIS }}>
          <ScrollView
            // El margen negativo y el relleno dan sitio a la sombra del buscador, que si no se corta a los lados.
            style={{ flex: 1, marginHorizontal: -CONTROLS_GAP }}
            contentContainerStyle={{ gap: CONTROLS_GAP, paddingHorizontal: CONTROLS_GAP }}
            showsVerticalScrollIndicator={false}
          >
            {controls}
          </ScrollView>
        </View>
        <View style={{ flexGrow: 1, flexShrink: 1, flexBasis: CONTENT_BASIS, maxWidth: CONTENT_MAX_WIDTH }}>
          {content}
        </View>
      </View>
      <TemplateBottomNav topGap={0}>{bottomNav}</TemplateBottomNav>
    </Screen>
  );
}
