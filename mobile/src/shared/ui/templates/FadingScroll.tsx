// Pieza interna de DashboardTemplate, HeroDetailTemplate, MapListTemplate y MessageTemplate: como FadingList, pero para bloques
// sueltos. Si todo cabe, con aire sobre lo que hay debajo, queda quieto; si no, se desplaza y se desvanece. No está en el Figma. No se exporta en index.ts.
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
};

// El scroll pasa 16 de su columna a cada lado, para no cortar la sombra de las tarjetas.
const SHADOW_BLEED = spacing.lg;

export function FadingScroll({ children, gap }: FadingScrollProps) {
  const { colors } = useTheme();
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  const { canScroll, onLayout, onContentSizeChange } = useCanScroll(LANDSCAPE_NAV_AIR);

  // Si estaba desplazado y ahora todo cabe, vuelve al inicio.
  useEffect(() => {
    if (!canScroll) scrollRef.current?.scrollTo({ y: 0, animated: false });
  }, [canScroll]);

  return (
    <View style={{ flex: 1, marginHorizontal: -SHADOW_BLEED }}>
      <ScrollView
        ref={scrollRef}
        style={{ flex: 1 }}
        contentContainerStyle={{ gap, paddingHorizontal: SHADOW_BLEED, paddingBottom: END_PADDING }}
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
