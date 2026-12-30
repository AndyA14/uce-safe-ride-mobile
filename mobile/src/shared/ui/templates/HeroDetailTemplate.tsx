// Plantilla de detalle con un hero arriba, hasta el borde de la pantalla (Figma: Estudiante/Detalle de ruta).
// Bloques: hero con controles flotantes, contenido y acción fija abajo. Sin BottomNav.
// El hero es lo único elástico: cede alto para que el contenido se vea completo. Si ni así cabe, se desplaza el centro.
import { useState, type ReactElement, type ReactNode } from 'react';
import { View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout, useTheme } from '@shared/theme';

import { FadingScroll } from './FadingScroll';
import {
  getHeroDetailLayout,
  getSideColumnWidth,
  HERO_BOTTOM_MIN,
  HERO_GAP,
  HERO_HEIGHT,
} from './heroDetailLayout';
import { MAP_CONTROLS_TOP } from './mapPanelLayout';
import { CONTENT_MAX_WIDTH, getLandscapeTop } from './screenLayout';

export type HeroDetailTemplateProps = {
  /** Debe llenar su contenedor, como MapView. */
  hero: ReactNode;
  /** Botones sobre el hero, a la altura de los controles de MapPanelTemplate. */
  controls: ReactNode;
  /** Bloques del contenido, cada uno con key. La plantilla pone la separación. */
  blocks: ReactElement[];
  /** Acción principal, fija abajo. */
  action: ReactNode;
};

// Medidas del Figma, sin token.
const SIDE_MARGIN = spacing.xl; // 24
const HERO_RADIUS = 32;

export function HeroDetailTemplate({ hero, controls, blocks, action }: HeroDetailTemplateProps) {
  const { colors } = useTheme();
  const { width, isPortrait, isLandscape } = useLayout();
  const insets = useSafeAreaInsets();
  const [screenHeight, setScreenHeight] = useState<number>();
  // Altos de los bloques y, al final, de la acción. Se miden sin las separaciones, para que no dependan de ellas.
  const [heights, setHeights] = useState<Record<number, number>>({});
  const handleHeight = (index: number, height: number) =>
    setHeights((current) => (current[index] === height ? current : { ...current, [index]: height }));

  const bottom = Math.max(insets.bottom, HERO_BOTTOM_MIN);
  const measured = [...blocks, action].map((_, index) => heights[index]);
  const isMeasured = screenHeight !== undefined && measured.every((height) => height !== undefined);
  const { heroHeight, gap } =
    isMeasured && !isLandscape
      ? getHeroDetailLayout(screenHeight - bottom, measured.reduce((sum, height) => sum + height, 0), blocks.length + 1)
      : { heroHeight: HERO_HEIGHT, gap: HERO_GAP };

  // En vertical no se aplican los lados, para no cambiar las medidas del Figma (igual que en MapPanelTemplate).
  const leftInset = isPortrait ? 0 : insets.left;
  const rightInset = isPortrait ? 0 : insets.right;

  const controlsStyle: ViewStyle = {
    position: 'absolute',
    top: Math.max(insets.top, MAP_CONTROLS_TOP),
    left: leftInset,
    right: isLandscape ? 0 : rightInset,
    alignItems: 'center',
    paddingHorizontal: SIDE_MARGIN,
  };

  const heroElement = (
    <>
      {/* El hero espera a las medidas: así el mapa se crea ya con su tamaño final. */}
      {isMeasured ? hero : null}
      <View pointerEvents="box-none" style={controlsStyle}>
        <View pointerEvents="box-none" style={{ width: '100%', maxWidth: isLandscape ? undefined : CONTENT_MAX_WIDTH - 2 * SIDE_MARGIN }}>
          {controls}
        </View>
      </View>
    </>
  );

  const body = (
    <>
      <FadingScroll gap={0}>
        <View style={{ paddingTop: isLandscape ? 0 : gap, gap }}>
          {blocks.map((block, index) => (
            <View key={block.key} onLayout={({ nativeEvent }) => handleHeight(index, nativeEvent.layout.height)}>
              {block}
            </View>
          ))}
        </View>
      </FadingScroll>
      <View onLayout={({ nativeEvent }) => handleHeight(blocks.length, nativeEvent.layout.height)}>{action}</View>
    </>
  );

  return (
    <View
      style={{ flex: 1, flexDirection: isLandscape ? 'row' : 'column', backgroundColor: colors.bg.app }}
      onLayout={({ nativeEvent }) => setScreenHeight(nativeEvent.layout.height)}
    >
      {isLandscape ? (
        // Desviación: el Figma no define horizontal. Hero a la izquierda, a todo el alto, y contenido a la derecha.
        <>
          <View style={{ flex: 1, overflow: 'hidden' }}>{heroElement}</View>
          <View
            style={{
              width: getSideColumnWidth(width, insets.right),
              paddingTop: getLandscapeTop(insets.top),
              paddingBottom: bottom,
              paddingLeft: SIDE_MARGIN,
              paddingRight: SIDE_MARGIN + insets.right,
            }}
          >
            {body}
          </View>
        </>
      ) : (
        // Desviación: en 1:1, que el Figma no define, el hero ocupa todo el ancho y lo demás no pasa de 480.
        <>
          <View
            style={{
              height: heroHeight,
              overflow: 'hidden',
              borderBottomLeftRadius: HERO_RADIUS,
              borderBottomRightRadius: HERO_RADIUS,
            }}
          >
            {heroElement}
          </View>
          <View
            style={{ flex: 1, paddingLeft: leftInset, paddingRight: rightInset, paddingBottom: bottom, alignItems: 'center' }}
          >
            <View style={{ flex: 1, width: '100%', maxWidth: CONTENT_MAX_WIDTH, paddingHorizontal: SIDE_MARGIN }}>
              {body}
            </View>
          </View>
        </>
      )}
    </View>
  );
}
