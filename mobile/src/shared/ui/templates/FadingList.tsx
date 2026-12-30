// Lista virtualizada para el bloque `list` de ListTemplate. Si todo cabe, queda quieta; si no, se desplaza y se
// desvanece antes de la BottomNav (ScrollFade), como DashboardTemplate. No está en el Figma.
import { useEffect, useRef } from 'react';
import { FlatList, View, type FlatListProps } from 'react-native';

import { useLayout, useTheme } from '@shared/theme';

import { LANDSCAPE_NAV_AIR } from './screenLayout';
import { ScrollFade } from './ScrollFade';
import { END_PADDING, useCanScroll } from './useCanScroll';

export type FadingListProps<T> = Pick<
  FlatListProps<T>,
  'data' | 'renderItem' | 'keyExtractor' | 'ListEmptyComponent'
> & {
  /** Separación entre elementos. */
  itemGap: number;
};

export function FadingList<T>({ itemGap, ...listProps }: FadingListProps<T>) {
  const { colors } = useTheme();
  const { isLandscape } = useLayout();
  const listRef = useRef<FlatList<T>>(null);
  const { canScroll, onLayout, onContentSizeChange } = useCanScroll(isLandscape ? LANDSCAPE_NAV_AIR : 0);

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
        onLayout={onLayout}
        onContentSizeChange={onContentSizeChange}
      />
      {canScroll ? <ScrollFade color={colors.bg.app} height={END_PADDING} /> : null}
    </View>
  );
}
