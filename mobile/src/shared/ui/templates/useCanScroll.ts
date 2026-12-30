// Pieza interna de FadingList y FadingScroll: mide si el contenido cabe y solo entonces deja desplazar.
import { useCallback, useState } from 'react';
import type { LayoutChangeEvent } from 'react-native';

import { spacing } from '@shared/theme';

import { hasHiddenContent } from './screenLayout';

// Espacio final del contenido: también el alto del desvanecimiento, para que al llegar al final no tape nada.
export const END_PADDING = spacing.lg; // 16

/**
 * `navAir`: aire que debe quedar bajo el contenido para no desplazarlo. Por defecto 0.
 * `onLayout` y `onContentSizeChange` van en el scroll, cuyo contenido debe llevar END_PADDING abajo.
 */
export function useCanScroll(navAir = 0) {
  const [availableHeight, setAvailableHeight] = useState<number>();
  const [contentHeight, setContentHeight] = useState<number>();
  return {
    // El espacio final no cuenta: si lo demás cabe sin él, no hay nada oculto.
    canScroll: hasHiddenContent(
      contentHeight === undefined ? undefined : contentHeight - END_PADDING + navAir,
      availableHeight,
    ),
    onLayout: useCallback(({ nativeEvent }: LayoutChangeEvent) => setAvailableHeight(nativeEvent.layout.height), []),
    onContentSizeChange: useCallback((_: number, height: number) => setContentHeight(height), []),
  };
}
