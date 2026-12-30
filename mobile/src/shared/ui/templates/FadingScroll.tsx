// Pieza interna de DashboardTemplate, HeroDetailTemplate, MapListTemplate, MessageTemplate, ProfileTemplate y RowListTemplate: como
// FadingList, pero para bloques sueltos. Si todo cabe, con aire sobre lo que hay debajo, queda quieto; si no, se desplaza y se desvanece. No está en el Figma. No se exporta en index.ts.
import { useEffect, useRef, type ComponentRef, type ReactNode } from 'react';
import { ScrollView, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

import { LANDSCAPE_NAV_AIR } from './screenLayout';
import { ScrollFade } from './ScrollFade';
import { END_PADDING, useCanScroll } from './useCanScroll';

type FadingScrollProps = {
  children: ReactNode;
  /** Separación entre bloques. */
  gap: number;
  /**
   * Para una tarjeta con sombra grande (elevation3, que sobresale 48): deja más sitio a los lados y, mientras todo cabe,
   * no recorta nada. No cambia la posición ni el alto del contenido.
   */
  hasLargeShadow?: boolean;
};

// El scroll pasa 16 de su columna a cada lado, para no cortar la sombra de las tarjetas.
const SHADOW_BLEED = spacing.lg;
const LARGE_SHADOW_BLEED = spacing['3xl']; // 48

export function FadingScroll({ children, gap, hasLargeShadow = false }: FadingScrollProps) {
  const { colors } = useTheme();
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  const { canScroll, onLayout, onContentSizeChange } = useCanScroll(LANDSCAPE_NAV_AIR);

  const bleed = hasLargeShadow ? LARGE_SHADOW_BLEED : SHADOW_BLEED;

  // Si estaba desplazado y ahora todo cabe, vuelve al inicio.
  useEffect(() => {
    if (!canScroll) scrollRef.current?.scrollTo({ y: 0, animated: false });
  }, [canScroll]);

  return (
    <View style={{ flex: 1, marginHorizontal: -bleed }}>
      <ScrollView
        ref={scrollRef}
        // Un ScrollView recorta por defecto. Si se desplaza tiene que hacerlo, para no pasar sobre la barra ni la acción.
        style={{ flex: 1, overflow: hasLargeShadow && !canScroll ? 'visible' : 'scroll' }}
        contentContainerStyle={{ gap, paddingHorizontal: bleed, paddingBottom: END_PADDING }}
        scrollEnabled={canScroll}
        showsVerticalScrollIndicator={false}
        onLayout={onLayout}
        onContentSizeChange={onContentSizeChange}
      >
        {children}
      </ScrollView>
      {canScroll ? <ScrollFade color={colors.bg.app} height={END_PADDING} /> : null}
    </View>
  );
}
