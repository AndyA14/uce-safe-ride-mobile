// Plantilla de una pantalla que solo tiene un aviso (vacío o error) bajo el TopBar. No está en el Figma.
// En vertical coloca igual que DetailTemplate, sin acción. Si el aviso no cabe, se desplaza y se desvanece abajo; el
// TopBar queda fijo, para que el botón de volver se vea siempre.
import type { ReactNode } from 'react';
import { View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout } from '@shared/theme';

import { FadingScroll } from './FadingScroll';
import { Screen } from './Screen';
import { getLandscapeTop } from './screenLayout';

export type MessageTemplateProps = {
  /** A todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /** El aviso, por ejemplo un ScreenState. */
  message: ReactNode;
};

const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24
const CONTENT_PADDING_TOP = spacing.lg; // 16

export function MessageTemplate({ topBar, message }: MessageTemplateProps) {
  const { isLandscape } = useLayout();
  const insets = useSafeAreaInsets();

  return (
    // En horizontal hay muy poco alto: se empieza justo bajo la barra de estado y sin los 16 sobre el aviso.
    <Screen topPadding={isLandscape ? getLandscapeTop(insets.top) : undefined}>
      {topBar}
      <View
        style={{
          flex: 1,
          paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
          paddingTop: isLandscape ? 0 : CONTENT_PADDING_TOP,
        }}
      >
        <FadingScroll gap={0}>{message}</FadingScroll>
      </View>
    </Screen>
  );
}
