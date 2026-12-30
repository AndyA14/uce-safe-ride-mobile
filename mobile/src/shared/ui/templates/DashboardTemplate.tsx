// Plantilla "Dashboard con hero" del Figma (página Plantillas, marco 390 × 844).
// Bloques: TopBar, hero o KPIs, aviso o estado (opcional), tarjeta principal y BottomNav.
// Solo distribuye: cada bloque llega armado por props.
import { Children, useState, type ReactNode } from 'react';
import { ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout, useTheme } from '@shared/theme';

import { BLOCK_GAP, getDashboardSpacing } from './dashboardSpacing';
import { FadingScroll } from './FadingScroll';
import { LandscapeColumns } from './LandscapeColumns';
import { Screen } from './Screen';
import { getSafeTop } from './screenLayout';
import { ScrollFade } from './ScrollFade';
import { TemplateBottomNav } from './TemplateBottomNav';

export type DashboardTemplateProps = {
  /** Bloque 1: a todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /** Bloque 2: hero o KPIs. */
  hero: ReactNode;
  /** Bloque 3: aviso o estado. Puede no aparecer. */
  notice?: ReactNode;
  /** Bloque 4: tarjeta principal. Si son varias, un arreglo con key: la plantilla pone la separación entre ellas. */
  mainCard: ReactNode;
  /** Bloque 5: barra inferior, fija abajo. */
  bottomNav: ReactNode;
  /**
   * No está en el Figma: en horizontal, `topBar` y `hero` van fijos en la columna izquierda y lo demás se desplaza en
   * la derecha, como en ListTemplate. Ahí `topBar` va sin su margen de 24. Por defecto, el `topBar` va encima de las
   * dos columnas y todo se desplaza junto.
   */
  splitLandscape?: boolean;
};

// Medidas del Figma (prototipo Estudiante/Inicio). Las que coinciden con un token lo usan.
const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24: bloques de 342 en 390
const CONTENT_PADDING_BOTTOM = spacing.lg; // 16: también el alto del desvanecimiento

export function DashboardTemplate({ topBar, hero, notice, mainCard, bottomNav, splitLandscape = false }: DashboardTemplateProps) {
  const { colors } = useTheme();
  const { isPortrait, isLandscape } = useLayout();
  const insets = useSafeAreaInsets();

  // Desviación del Figma, solo en vertical: para que Inicio se vea completo también en pantallas de 360 × 800,
  // arriba se usa el área segura real (getSafeTop), el contenido llega hasta la BottomNav y, si falta aire, las
  // separaciones se compactan (getDashboardSpacing). Solo si ni así cabe se desplaza, con 16 al final y el
  // desvanecimiento. En horizontal y 1:1 siempre puede desplazarse y la separación es 16.
  const blocks = Children.toArray([hero, notice, mainCard]);
  const [availableHeight, setAvailableHeight] = useState<number>();
  // Alto de cada bloque, por posición. Se miden por separado para que la medida no dependa de la separación.
  const [blockHeights, setBlockHeights] = useState<Record<number, number>>({});
  const spacingResult = getDashboardSpacing(
    blocks.map((_, index) => blockHeights[index]),
    availableHeight,
  );
  const canScroll = !isPortrait || spacingResult.canScroll;

  const handleBlockLayout = (index: number, height: number) =>
    setBlockHeights((current) => (current[index] === height ? current : { ...current, [index]: height }));

  if (isLandscape && splitLandscape) {
    return (
      <LandscapeColumns
        controls={
          <>
            {topBar}
            {hero}
          </>
        }
        content={
          <FadingScroll gap={BLOCK_GAP}>
            {notice}
            {mainCard}
          </FadingScroll>
        }
        bottomNav={bottomNav}
      />
    );
  }

  return (
    <Screen
      fullWidth={isLandscape}
      topPadding={isPortrait ? getSafeTop(insets.top) : undefined}
      // Margen seguro lateral: en horizontal los botones del sistema o la cámara quedan a los lados.
      style={isLandscape ? { paddingLeft: insets.left, paddingRight: insets.right } : undefined}
    >
      {/* Desviación: el Figma no define horizontal ni 1:1. Ahí hay poco alto, así que el TopBar se desplaza con el
          contenido en lugar de quedar fijo. En vertical queda fijo arriba. */}
      {isPortrait ? topBar : null}
      {/* No está en el Figma: la zona central desplaza para que la BottomNav quede fija
          aunque el contenido no quepa en la pantalla. */}
      <View style={{ flex: 1 }}>
        <ScrollView
          style={{ flex: 1 }}
          contentContainerStyle={{ paddingBottom: canScroll ? CONTENT_PADDING_BOTTOM : 0 }}
          scrollEnabled={canScroll}
          showsVerticalScrollIndicator={false}
          onLayout={({ nativeEvent }) => setAvailableHeight(nativeEvent.layout.height)}
        >
          {isPortrait ? (
            <View
              style={{
                paddingTop: spacingResult.gap,
                paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
                gap: spacingResult.gap,
              }}
            >
              {blocks.map((block, index) => (
                <View key={index} onLayout={({ nativeEvent }) => handleBlockLayout(index, nativeEvent.layout.height)}>
                  {block}
                </View>
              ))}
            </View>
          ) : (
            <View style={{ gap: BLOCK_GAP }}>
              {topBar}
              {isLandscape ? (
                // No está en el Figma: en horizontal el contenido va en dos columnas (izquierda hero y aviso,
                // derecha tarjeta principal), que se desplazan juntas con el TopBar.
                <View style={{ flexDirection: 'row', paddingHorizontal: CONTENT_PADDING_HORIZONTAL, gap: BLOCK_GAP }}>
                  <View style={{ flex: 1, gap: BLOCK_GAP }}>
                    {hero}
                    {notice}
                  </View>
                  <View style={{ flex: 1, gap: BLOCK_GAP }}>{mainCard}</View>
                </View>
              ) : (
                // Cuadrada: una columna, como en vertical.
                <View style={{ paddingHorizontal: CONTENT_PADDING_HORIZONTAL, gap: BLOCK_GAP }}>
                  {hero}
                  {notice}
                  {mainCard}
                </View>
              )}
            </View>
          )}
        </ScrollView>
        {/* No está en el Figma: el mismo desvanecimiento del panel de paradas (BottomSheet). */}
        {canScroll ? <ScrollFade color={colors.bg.app} height={CONTENT_PADDING_BOTTOM} /> : null}
      </View>
      <TemplateBottomNav topGap={isPortrait ? 0 : undefined}>{bottomNav}</TemplateBottomNav>
    </Screen>
  );
}
