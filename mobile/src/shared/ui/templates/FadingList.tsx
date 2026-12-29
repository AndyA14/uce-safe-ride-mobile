// Lista virtualizada para el bloque `list` de ListTemplate. Si todo cabe, queda quieta; si no, se desplaza y se
// desvanece antes de la BottomNav (ScrollFade), como DashboardTemplate. No está en el Figma.
import { useEffect, useRef, useState } from 'react';
import { FlatList, View, type FlatListProps } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

import { hasHiddenContent } from './screenLayout';
import { ScrollFade } from './ScrollFade';

export type FadingListProps<T> = Pick<
  FlatListProps<T>,
  'data' | 'renderItem' | 'keyExtractor' | 'ListEmptyComponent'
> & {
  /** Separación entre elementos. */
  itemGap: number;
};

// Espacio final del contenido: también el alto del desvanecimiento, para que al llegar al final no tape nada.
const END_PADDING = spacing.lg; // 16

export function FadingList<T>({ itemGap, ...listProps }: FadingListProps<T>) {
  const { colors } = useTheme();
  const listRef = useRef<FlatList<T>>(null);
  const [availableHeight, setAvailableHeight] = useState<number>();
  const [contentHeight, setContentHeight] = useState<number>();
  // El espacio final no cuenta: si los elementos caben sin él, no hay nada oculto.
  const canScroll = hasHiddenContent(
    contentHeight === undefined ? undefined : contentHeight - END_PADDING,
    availableHeight,
  );

  // Si estaba desplazada y ahora todo cabe (por ejemplo, al filtrar o girar), vuelve al inicio.
  useEffect(() => {
    if (!canScroll) listRef.current?.scrollToOffset({ offset: 0, animated: false });
  }, [canScroll]);

  return (
    <View style={{ flex: 1 }}>
      <FlatList
        ref={listRef}
        {...listProps}
        style={{ flex: 1 }}
        contentContainerStyle={{ gap: itemGap, paddingBottom: END_PADDING }}
        scrollEnabled={canScroll}
        showsVerticalScrollIndicator={false}
        // Con el teclado abierto, tocar un elemento no necesita dos toques.
        keyboardShouldPersistTaps="handled"
        onLayout={({ nativeEvent }) => setAvailableHeight(nativeEvent.layout.height)}
        onContentSizeChange={(_, height) => setContentHeight(height)}
      />
      {canScroll ? <ScrollFade color={colors.bg.app} height={END_PADDING} /> : null}
    </View>
  );
}
