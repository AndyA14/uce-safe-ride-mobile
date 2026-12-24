// Plantilla "Dashboard con hero" del Figma (página Plantillas, marco 390 × 844).
// Bloques: TopBar, hero o KPIs, aviso o estado (opcional), tarjeta principal y BottomNav.
// Solo distribuye: cada bloque llega armado por props.
import type { ReactNode } from 'react';
import { ScrollView, View, type ViewStyle } from 'react-native';

import { spacing, useLayout } from '@shared/theme';

import { Screen } from './Screen';
import { CONTENT_MAX_WIDTH } from './screenLayout';

export type DashboardTemplateProps = {
  /** Bloque 1: a todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /** Bloque 2: hero o KPIs. */
  hero: ReactNode;
  /** Bloque 3: aviso o estado. Puede no aparecer. */
  notice?: ReactNode;
  /** Bloque 4: tarjeta principal. */
  mainCard: ReactNode;
  /** Bloque 5: barra inferior, fija abajo. */
  bottomNav: ReactNode;
};

// Medidas del Figma (prototipo Estudiante/Inicio). Las que coinciden con un token lo usan.
const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24: bloques de 342 en 390
const BLOCK_GAP = spacing.lg; // 16
// TopBar en y = 54 con 64 de alto (termina en 118) y hero en y = 134: 16 entre ambos.
const CONTENT_PADDING_TOP = spacing.lg; // 16
const CONTENT_PADDING_BOTTOM = spacing.lg; // 16
const NAV_PADDING_TOP = spacing.lg; // 16

export function DashboardTemplate({ topBar, hero, notice, mainCard, bottomNav }: DashboardTemplateProps) {
  const { isLandscape } = useLayout();

  // No está en el Figma: la zona central desplaza para que la BottomNav quede fija
  // aunque el contenido no quepa en la pantalla.
  const scrollContentStyle: ViewStyle = {
    gap: BLOCK_GAP,
    paddingTop: CONTENT_PADDING_TOP,
    paddingBottom: CONTENT_PADDING_BOTTOM,
  };

  if (isLandscape) {
    // No está en el Figma: en horizontal el contenido va en dos columnas
    // (izquierda hero y aviso, derecha tarjeta principal), cada una con su scroll.
    const rowStyle: ViewStyle = {
      flex: 1,
      flexDirection: 'row',
      paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
      gap: BLOCK_GAP,
    };

    // No está en el Figma: la BottomNav se centra y no pasa de CONTENT_MAX_WIDTH (480)
    // para que no se estire a todo el ancho.
    const navWrapperStyle: ViewStyle = {
      alignItems: 'center',
      paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
      paddingTop: NAV_PADDING_TOP,
    };

    return (
      <Screen fullWidth>
        {topBar}
        <View style={rowStyle}>
          <ScrollView
            style={{ flex: 1 }}
            contentContainerStyle={scrollContentStyle}
            showsVerticalScrollIndicator={false}
          >
            {hero}
            {notice}
          </ScrollView>
          <ScrollView
            style={{ flex: 1 }}
            contentContainerStyle={scrollContentStyle}
            showsVerticalScrollIndicator={false}
          >
            {mainCard}
          </ScrollView>
        </View>
        <View style={navWrapperStyle}>
          <View style={{ width: '100%', maxWidth: CONTENT_MAX_WIDTH }}>{bottomNav}</View>
        </View>
      </Screen>
    );
  }

  // Vertical y cuadrada: una columna, como el Figma.
  return (
    <Screen>
      {topBar}
      <ScrollView
        style={{ flex: 1 }}
        contentContainerStyle={[scrollContentStyle, { paddingHorizontal: CONTENT_PADDING_HORIZONTAL }]}
        showsVerticalScrollIndicator={false}
      >
        {hero}
        {notice}
        {mainCard}
      </ScrollView>
      <View style={{ marginHorizontal: CONTENT_PADDING_HORIZONTAL, paddingTop: NAV_PADDING_TOP }}>{bottomNav}</View>
    </Screen>
  );
}
