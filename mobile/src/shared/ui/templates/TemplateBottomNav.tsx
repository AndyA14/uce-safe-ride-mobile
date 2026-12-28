// Pieza interna de las plantillas: coloca la BottomNav fija abajo, igual en todas.
// No se exporta en index.ts: solo la usan las plantillas de esta carpeta.
import type { ReactNode } from 'react';
import { View, type ViewStyle } from 'react-native';

import { spacing, useLayout } from '@shared/theme';

import { CONTENT_MAX_WIDTH } from './screenLayout';

type TemplateBottomNavProps = {
  children: ReactNode;
  /** Espacio sobre la nav. Por defecto 16. */
  topGap?: number;
};

// Medidas del Figma: margen lateral de 24 (nav de 342 en 390) y 16 sobre la nav.
const NAV_MARGIN_HORIZONTAL = spacing.xl; // 24
const NAV_PADDING_TOP = spacing.lg; // 16

export function TemplateBottomNav({ children, topGap = NAV_PADDING_TOP }: TemplateBottomNavProps) {
  const { isLandscape } = useLayout();

  if (isLandscape) {
    // No está en el Figma: la BottomNav se centra y no pasa de CONTENT_MAX_WIDTH (480)
    // para que no se estire a todo el ancho.
    const navWrapperStyle: ViewStyle = {
      alignItems: 'center',
      paddingHorizontal: NAV_MARGIN_HORIZONTAL,
      paddingTop: topGap,
    };

    return (
      <View style={navWrapperStyle}>
        <View style={{ width: '100%', maxWidth: CONTENT_MAX_WIDTH }}>{children}</View>
      </View>
    );
  }

  return <View style={{ marginHorizontal: NAV_MARGIN_HORIZONTAL, paddingTop: topGap }}>{children}</View>;
}
