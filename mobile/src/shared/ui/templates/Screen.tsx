// Plantilla base de toda pantalla: fondo de la app, márgenes seguros arriba y abajo,
// y contenido centrado con ancho máximo en 1:1 y 16:9. No desplaza: cada plantilla
// decide dónde va el scroll.
import type { ReactNode } from 'react';
import { View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { useLayout, useTheme } from '@shared/theme';

import { getContentWidth, getScreenInsets } from './screenLayout';

export type ScreenProps = {
  children: ReactNode;
  /** Estilo extra para el contenedor interno (el que tiene el ancho del contenido). */
  style?: ViewStyle;
  /**
   * Usa todo el ancho de la ventana, sin el tope de 480. No está en el Figma:
   * en horizontal lo usan las plantillas de dos columnas, porque en 480 no caben dos columnas.
   */
  fullWidth?: boolean;
  /** Margen superior, si no es el de siempre: el área segura con un mínimo de 54. */
  topPadding?: number;
  /** Margen inferior, si no es el de siempre: el área segura con un mínimo de 34. */
  bottomPadding?: number;
};

export function Screen({ children, style, fullWidth = false, topPadding, bottomPadding }: ScreenProps) {
  const { colors } = useTheme();
  const { width, shape } = useLayout();
  const insets = useSafeAreaInsets();
  const { top, bottom } = getScreenInsets(insets.top, insets.bottom);

  // El fondo cubre toda la ventana, también fuera del ancho máximo del contenido.
  const rootStyle: ViewStyle = {
    flex: 1,
    backgroundColor: colors.bg.app,
    paddingTop: topPadding ?? top,
    paddingBottom: bottomPadding ?? bottom,
  };

  // Sin margen lateral: el TopBar ya trae 24 y cada plantilla pone el 24 a sus bloques.
  const contentStyle: ViewStyle = {
    flex: 1,
    alignSelf: 'center',
    width: getContentWidth(width, shape, fullWidth),
  };

  return (
    <View style={rootStyle}>
      <View style={[contentStyle, style]}>{children}</View>
    </View>
  );
}
