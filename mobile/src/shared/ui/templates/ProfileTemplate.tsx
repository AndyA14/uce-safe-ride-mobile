// Plantilla de un perfil: tarjeta grande, bloques y acción fija abajo (Figma: Estudiante/Perfil del conductor).
// Sin BottomNav. Desviación: si falta alto, los espacios, la tarjeta y los bloques ceden (en ese orden) para que todo
// se vea completo. Si ni así cabe, se desplaza el contenido; la barra y la acción quedan fijas.
import { useState, type ReactElement, type ReactNode } from 'react';
import { View, type LayoutChangeEvent } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout } from '@shared/theme';

import { FadingScroll } from './FadingScroll';
import { getContentSavings, getProfileBottom, getProfileLayout, PROFILE_FIGMA } from './profileLayout';
import { Screen } from './Screen';
import { getLandscapeTop, getSafeTop, LANDSCAPE_NAV_AIR } from './screenLayout';

export type ProfileTemplateProps = {
  /** A todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /** `density` va de 1 (medidas del Figma) a 0 (las mínimas). El ancho no debe depender de ella. */
  renderCard: (density: number) => ReactNode;
  /** Bloques bajo la tarjeta, cada uno con key. `density`, igual que en renderCard. */
  renderBlocks: (density: number) => ReactElement[];
  /** Cuánto alto ahorra la tarjeta entre densidad 1 y 0. */
  cardSavings: number;
  /** Cuánto alto ahorran en total los bloques entre densidad 1 y 0. */
  blockSavings: number;
  /** Acción principal, fija abajo. */
  action: ReactNode;
};

const SIDE_MARGIN = spacing.xl; // 24
const COLUMNS_GAP = spacing.xl; // 24
// Ancho de las tarjetas en el Figma. En 1:1 y horizontal no se estiran más.
const CARD_MAX_WIDTH = 345;
// Diferencias menores entre dos medidas son redondeo a píxeles: ignorarlas evita recalcular sin fin.
const MEASURE_TOLERANCE = 1;

export function ProfileTemplate({
  topBar,
  renderCard,
  renderBlocks,
  cardSavings,
  blockSavings,
  action,
}: ProfileTemplateProps) {
  const { isLandscape, isPortrait } = useLayout();
  const insets = useSafeAreaInsets();
  // Alto del contenido con las medidas del Figma, aunque se haya medido compactado.
  const [figmaHeight, setFigmaHeight] = useState<number>();
  const [availableHeight, setAvailableHeight] = useState<number>();

  if (isLandscape) {
    // Desviación: el Figma no define horizontal. Tarjeta a la izquierda; a la derecha, barra y acción fijas y los
    // bloques desplazables. La barra no cruza la pantalla: bajo ella la tarjeta (288) no cabría entera en 360 de alto.
    return (
      <Screen
        fullWidth
        topPadding={getLandscapeTop(insets.top)}
        bottomPadding={0}
        style={{ paddingLeft: insets.left, paddingRight: insets.right }}
      >
        <View
          style={{
            flex: 1,
            flexDirection: 'row',
            justifyContent: 'center',
            gap: COLUMNS_GAP,
            paddingHorizontal: SIDE_MARGIN,
            paddingBottom: Math.max(insets.bottom, LANDSCAPE_NAV_AIR),
          }}
        >
          <View style={{ flex: 1, maxWidth: CARD_MAX_WIDTH }}>
            <FadingScroll gap={0} hasLargeShadow>
              {renderCard(1)}
            </FadingScroll>
          </View>
          <View style={{ flex: 1, maxWidth: CARD_MAX_WIDTH }}>
            {/* El TopBar trae su margen de 24: aquí la columna ya está separada. */}
            <View style={{ marginHorizontal: -SIDE_MARGIN }}>{topBar}</View>
            <View style={{ flex: 1, paddingTop: PROFILE_FIGMA.gap }}>
              <FadingScroll gap={PROFILE_FIGMA.gap}>{renderBlocks(1)}</FadingScroll>
            </View>
            {action}
          </View>
        </View>
      </Screen>
    );
  }

  // Separaciones: sobre la tarjeta y sobre cada bloque. La cantidad de bloques no depende de la densidad.
  const savings = { gapCount: renderBlocks(1).length + 1, card: cardSavings, blocks: blockSavings };
  const layout = getProfileLayout(figmaHeight, availableHeight, savings);

  const handleContentLayout = ({ nativeEvent }: LayoutChangeEvent) => {
    const nextFigmaHeight = nativeEvent.layout.height + getContentSavings(layout, savings);
    setFigmaHeight((current) =>
      current !== undefined && Math.abs(current - nextFigmaHeight) <= MEASURE_TOLERANCE ? current : nextFigmaHeight,
    );
  };

  return (
    // El margen superior es el área segura real, no los 54 del Figma (igual que en DashboardTemplate).
    <Screen
      topPadding={getSafeTop(insets.top)}
      bottomPadding={getProfileBottom(insets.bottom)}
      style={isPortrait ? undefined : { maxWidth: CARD_MAX_WIDTH + 2 * SIDE_MARGIN }}
    >
      {topBar}
      <View
        style={{ flex: 1, marginHorizontal: SIDE_MARGIN }}
        onLayout={({ nativeEvent }) => setAvailableHeight(nativeEvent.layout.height)}
      >
        <FadingScroll gap={0} hasLargeShadow>
          <View style={{ paddingTop: layout.gap, gap: layout.gap }} onLayout={handleContentLayout}>
            {renderCard(layout.cardDensity)}
            {renderBlocks(layout.blockDensity)}
          </View>
        </FadingScroll>
      </View>
      <View style={{ marginHorizontal: SIDE_MARGIN }}>{action}</View>
    </Screen>
  );
}
