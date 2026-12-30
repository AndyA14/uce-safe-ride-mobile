// Plantilla de pocas filas altas con un selector arriba y una leyenda debajo (Figma: Estudiante/Buses de la ruta).
// Sin BottomNav. Desviaciones: en filas más angostas que las del Figma la insignia va bajo el texto; y si falta alto,
// ceden las separaciones y la leyenda para que todo se vea completo. Si ni así cabe, se desplaza solo la lista.
import { useState, type ReactElement, type ReactNode } from 'react';
import { useWindowDimensions, View, type LayoutChangeEvent } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout } from '@shared/theme';

import { FadingScroll } from './FadingScroll';
import { getMapListBottom, LIST_BOTTOM_AIR } from './mapListLayout';
import {
  getBadgePlacement,
  getRowListColumns,
  getRowListLayout,
  ROW_LIST_FIGMA,
  ROW_LIST_MIN,
  ROW_WIDTH,
  type BadgePlacement,
  type MeasuredRows,
} from './rowListLayout';
import { Screen } from './Screen';
import { getLandscapeTop, getSafeTop } from './screenLayout';

export type RowListTemplateProps = {
  /** A todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /** Ancho que necesita `topBar`, sin sus márgenes, para su título en una línea. Se usa en horizontal. */
  topBarMinWidth: number;
  /** Entre la barra y la lista, por ejemplo un SegmentedControl. */
  selector: ReactNode;
  /** Las filas, cada una con key. `badgePlacement`: dónde va su insignia. */
  renderRows: (badgePlacement: BadgePlacement) => ReactElement[];
  /** Caja bajo la lista, con ese relleno arriba y abajo. */
  renderLegend: (paddingVertical: number) => ReactNode;
};

const SIDE_MARGIN = spacing.xl; // 24
// Horizontal, que no está en el Figma: entre columnas, lo mismo que entre filas.
const COLUMNS_GAP = ROW_LIST_FIGMA.rowGap;
// Diferencias menores entre dos medidas son redondeo a píxeles: ignorarlas evita recalcular sin fin.
const MEASURE_TOLERANCE = 1;

export function RowListTemplate(props: RowListTemplateProps) {
  const { isLandscape } = useLayout();
  const { width, height, fontScale } = useWindowDimensions();
  if (isLandscape) return <RowListLandscape {...props} />;
  // Con otra ventana u otro tamaño de letra, las medidas anteriores no sirven: la key las borra.
  return <RowListPortrait key={`${width}-${height}-${fontScale}`} {...props} />;
}

function RowListPortrait({ topBar, selector, renderRows, renderLegend }: RowListTemplateProps) {
  const { width, isPortrait } = useLayout();
  const insets = useSafeAreaInsets();
  const [availableHeight, setAvailableHeight] = useState<number>();
  const [legendHeight, setLegendHeight] = useState<number>();
  // La lista más alta que se ha visto: al cambiar de opción en el selector, la barra y el selector no se mueven.
  const [rows, setRows] = useState<MeasuredRows>();

  const { gap, rowGap, legendPadding, fits, isReady } = getRowListLayout({ availableHeight, legendHeight, rows });
  const rowWidth = isPortrait ? width - 2 * SIDE_MARGIN : ROW_WIDTH;
  const rowElements = renderRows(getBadgePlacement(rowWidth));

  const handleRowsLayout = ({ nativeEvent }: LayoutChangeEvent) => {
    const count = rowElements.length;
    const height = nativeEvent.layout.height - Math.max(count - 1, 0) * rowGap;
    setRows((current) =>
      current !== undefined && height <= current.height + MEASURE_TOLERANCE ? current : { height, count },
    );
  };
  const handleLegendLayout = ({ nativeEvent }: LayoutChangeEvent) => {
    const nextHeight = nativeEvent.layout.height + 2 * (ROW_LIST_FIGMA.legendPadding - legendPadding);
    setLegendHeight((current) =>
      current !== undefined && Math.abs(current - nextHeight) <= MEASURE_TOLERANCE ? current : nextHeight,
    );
  };

  const list = (
    <View style={{ gap: rowGap }} onLayout={handleRowsLayout}>
      {rowElements}
    </View>
  );
  // Invisibles hasta tener las medidas, para que no se vea el acomodo.
  const opacity = isReady ? 1 : 0;

  return (
    // El margen superior es el área segura real, no los 54 del Figma (igual que en DashboardTemplate).
    <Screen
      topPadding={getSafeTop(insets.top)}
      bottomPadding={getMapListBottom(insets.bottom) + LIST_BOTTOM_AIR}
      style={isPortrait ? undefined : { maxWidth: ROW_WIDTH + 2 * SIDE_MARGIN }}
    >
      <View style={{ flex: 1, gap }} onLayout={({ nativeEvent }) => setAvailableHeight(nativeEvent.layout.height)}>
        {topBar}
        <View style={{ marginHorizontal: SIDE_MARGIN }}>{selector}</View>
        <View style={{ flex: fits ? undefined : 1, marginHorizontal: SIDE_MARGIN, opacity }}>
          {fits ? list : <FadingScroll gap={0}>{list}</FadingScroll>}
        </View>
        <View style={{ marginHorizontal: SIDE_MARGIN, opacity }} onLayout={handleLegendLayout}>
          {renderLegend(legendPadding)}
        </View>
      </View>
    </Screen>
  );
}

// Desviación: el Figma no define horizontal. Barra y selector fijos, en una misma fila si caben sin partir sus textos;
// debajo, las filas de dos en dos, sin pasar del ancho del Figma, y la leyenda al final del scroll.
function RowListLandscape({ topBar, topBarMinWidth, selector, renderRows, renderLegend }: RowListTemplateProps) {
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const usableWidth = width - insets.left - insets.right - 2 * SIDE_MARGIN;
  const { columnWidth, isHeaderInline } = getRowListColumns(usableWidth, COLUMNS_GAP, topBarMinWidth);
  const rowElements = renderRows(getBadgePlacement(columnWidth));
  const pairs = rowElements.filter((_, index) => index % 2 === 0).map((row, index) => [row, rowElements[2 * index + 1]]);

  return (
    <Screen
      fullWidth
      topPadding={getLandscapeTop(insets.top)}
      bottomPadding={insets.bottom}
      style={{ paddingLeft: insets.left, paddingRight: insets.right }}
    >
      <View style={{ flex: 1, alignSelf: 'center', width: 2 * columnWidth + COLUMNS_GAP, gap: ROW_LIST_MIN.gap }}>
        <View
          style={
            isHeaderInline
              ? { flexDirection: 'row', alignItems: 'center', gap: COLUMNS_GAP }
              : { gap: ROW_LIST_MIN.gap }
          }
        >
          <View style={isHeaderInline ? { flex: 1 } : undefined}>
            {/* El TopBar trae su margen de 24: aquí el contenido ya está separado del borde. */}
            <View style={{ marginHorizontal: -SIDE_MARGIN }}>{topBar}</View>
          </View>
          <View style={{ width: ROW_WIDTH, maxWidth: '100%' }}>{selector}</View>
        </View>
        <FadingScroll gap={ROW_LIST_FIGMA.rowGap}>
          {pairs.map((pair) => (
            <View key={pair[0].key} style={{ flexDirection: 'row', gap: COLUMNS_GAP }}>
              {pair.map((row, index) => (
                <View key={index} style={{ width: columnWidth }}>
                  {row}
                </View>
              ))}
            </View>
          ))}
          <View style={{ width: columnWidth }}>{renderLegend(ROW_LIST_FIGMA.legendPadding)}</View>
        </FadingScroll>
      </View>
    </Screen>
  );
}
