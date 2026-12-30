// Plantilla de un mapa en tarjeta con una lista debajo (Figma: Estudiante/Paradas de la ruta). Sin BottomNav.
// Desviación: si falta alto, las separaciones, el mapa y las filas ceden (en ese orden) para que la lista se vea
// completa. Si ni así cabe, se desplaza solo la lista.
import { useState, type ReactNode } from 'react';
import { useWindowDimensions, View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout, useTheme } from '@shared/theme';

import { FadingScroll } from './FadingScroll';
import { getMapListBottom, getMapListLayout, MAP_LIST_FIGMA, MAP_LIST_MIN } from './mapListLayout';
import { Screen } from './Screen';
import { getLandscapeTop, getSafeTop, LANDSCAPE_NAV_AIR } from './screenLayout';

export type MapListTemplateProps = {
  /** A todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /** Debe llenar su contenedor, como MapView. La plantilla pone el alto y el radio de la tarjeta. */
  map: ReactNode;
  /** Entre el mapa y la lista, por ejemplo un SegmentedControl. */
  selector: ReactNode;
  /** La lista. `rowHeight`: alto de cada fila, menos la última, que solo mide su texto. */
  renderList: (rowHeight: number) => ReactNode;
  rowCount: number;
};

const SIDE_MARGIN = spacing.xl; // 24
// Horizontal, que no está en el Figma: la lista mide lo mismo que en vertical y el mapa usa lo que sobra.
const COLUMNS_GAP = spacing.xl; // 24
const LIST_COLUMN_BASIS = 345;
const MAP_COLUMN_BASIS = 200;

export function MapListTemplate({ topBar, map, selector, renderList, rowCount }: MapListTemplateProps) {
  const { colors, radius } = useTheme();
  const { isLandscape } = useLayout();
  const { fontScale } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const [availableHeight, setAvailableHeight] = useState<number>();

  const cardStyle: ViewStyle = { borderRadius: radius.lg, overflow: 'hidden', backgroundColor: colors.map.land };

  if (isLandscape) {
    // Desviación: el Figma no define horizontal. Mapa a la izquierda y lo demás a la derecha; se desplaza la lista.
    return (
      <Screen
        fullWidth
        topPadding={getLandscapeTop(insets.top)}
        bottomPadding={insets.bottom}
        style={{ paddingLeft: insets.left, paddingRight: insets.right }}
      >
        <View style={{ flex: 1, flexDirection: 'row', gap: COLUMNS_GAP, paddingHorizontal: SIDE_MARGIN }}>
          <View
            style={[
              cardStyle,
              { flexGrow: 1, flexShrink: 1, flexBasis: MAP_COLUMN_BASIS, marginBottom: LANDSCAPE_NAV_AIR },
            ]}
          >
            {map}
          </View>
          <View style={{ flexShrink: 1, flexBasis: LIST_COLUMN_BASIS, gap: MAP_LIST_MIN.gap }}>
            {/* El TopBar trae su margen de 24: aquí la columna ya está separada. */}
            <View style={{ marginHorizontal: -SIDE_MARGIN }}>{topBar}</View>
            {selector}
            <FadingScroll gap={0}>{renderList(MAP_LIST_FIGMA.rowHeight)}</FadingScroll>
          </View>
        </View>
      </Screen>
    );
  }

  const { gap, mapHeight, rowHeight } =
    availableHeight === undefined ? MAP_LIST_FIGMA : getMapListLayout(availableHeight, rowCount, fontScale);

  return (
    // El margen superior es el área segura real, no los 54 del Figma (igual que en DashboardTemplate).
    <Screen topPadding={getSafeTop(insets.top)} bottomPadding={getMapListBottom(insets.bottom)}>
      <View style={{ flex: 1, gap }} onLayout={({ nativeEvent }) => setAvailableHeight(nativeEvent.layout.height)}>
        {topBar}
        {/* El mapa espera a la medida: así se crea ya con su tamaño final. */}
        <View style={[cardStyle, { height: mapHeight, marginHorizontal: SIDE_MARGIN }]}>
          {availableHeight === undefined ? null : map}
        </View>
        <View style={{ marginHorizontal: SIDE_MARGIN }}>{selector}</View>
        <View style={{ flex: 1, marginHorizontal: SIDE_MARGIN }}>
          <FadingScroll gap={0}>{renderList(rowHeight)}</FadingScroll>
        </View>
      </View>
    </Screen>
  );
}
