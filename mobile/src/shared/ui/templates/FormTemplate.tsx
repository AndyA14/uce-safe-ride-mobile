// Variante de DetailTemplate para formularios que el Figma muestra completos, sin BottomNav: TopBar, bloques y acción
// fija abajo. Los espacios se compactan lo justo para que todo quepa; si ni así cabe, se desplaza solo el centro.
import { useRef, useState, type ComponentRef, type ReactElement, type ReactNode } from 'react';
import { KeyboardAvoidingView, ScrollView, TextInput, View, type LayoutChangeEvent } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout, useTheme } from '@shared/theme';

import {
  getFormDensity,
  getFormSavings,
  getFormSpacing,
  getRevealOffset,
  getSizeWithoutKeyboard,
  type Size,
} from './formSpacing';
import { Screen } from './Screen';
import { getLandscapeTop, getSafeTop, hasHiddenContent } from './screenLayout';
import { ScrollFade } from './ScrollFade';

export type FormTemplateProps = {
  /** A todo el ancho (el TopBar ya trae su margen de 24). */
  topBar: ReactNode;
  /**
   * Los bloques, cada uno con key. `density` va de 1 (espacios del Figma) a 0 (los mínimos): los espacios de adentro
   * deben bajar en proporción. El ancho no debe depender de ella, porque cambiaría las líneas de los textos.
   */
  renderBlocks: (density: number) => ReactElement[];
  /** Cuánto alto ahorran en total los espacios de adentro de los bloques entre densidad 1 y 0. */
  blockSavings: number;
  /** Acción principal, fija abajo. */
  action: ReactNode;
};

const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24
const KEYBOARD_GAP = spacing.sm; // 8: entre la acción y el teclado
// Diferencias menores entre dos medidas son redondeo a píxeles: ignorarlas evita recalcular sin fin.
const MEASURE_TOLERANCE = 1;

export function FormTemplate({ topBar, renderBlocks, blockSavings, action }: FormTemplateProps) {
  const { colors } = useTheme();
  const { isLandscape } = useLayout();
  const insets = useSafeAreaInsets();
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  const contentRef = useRef<ComponentRef<typeof View>>(null);
  const scrollY = useRef(0);

  // Alto del contenido con los espacios del Figma, aunque se haya medido compactado.
  const [figmaHeight, setFigmaHeight] = useState<number>();
  const [contentHeight, setContentHeight] = useState<number>();
  const [visibleHeight, setVisibleHeight] = useState<number>();
  const [sizeWithoutKeyboard, setSizeWithoutKeyboard] = useState<Size>();

  // La cantidad de bloques no depende de la densidad.
  const savings = blockSavings + getFormSavings(renderBlocks(1).length);
  const density = getFormDensity(figmaHeight, sizeWithoutKeyboard?.height, savings);
  const formSpacing = getFormSpacing(density);
  const canScroll = hasHiddenContent(contentHeight, visibleHeight);

  // Desviación: el margen superior es el área segura real, no los 54 del Figma (igual que en DashboardTemplate).
  const topPadding = isLandscape ? getLandscapeTop(insets.top) : getSafeTop(insets.top);

  const handleContentLayout = ({ nativeEvent }: LayoutChangeEvent) => {
    const { height } = nativeEvent.layout;
    const nextFigmaHeight = height + (1 - density) * savings;
    setContentHeight(height);
    setFigmaHeight((current) =>
      current !== undefined && Math.abs(current - nextFigmaHeight) <= MEASURE_TOLERANCE ? current : nextFigmaHeight,
    );
  };

  const handleScrollLayout = ({ nativeEvent }: LayoutChangeEvent) => {
    const { width, height } = nativeEvent.layout;
    setVisibleHeight(height);
    setSizeWithoutKeyboard((current) => getSizeWithoutKeyboard(current, { width, height }));

    // Al abrirse el teclado el centro se achica: se desplaza si el campo en foco quedó tapado.
    const content = contentRef.current;
    if (!content) return;
    TextInput.State.currentlyFocusedInput()?.measureLayout(content, (_x, y, _width, fieldHeight) => {
      const offset = getRevealOffset({ y, height: fieldHeight }, scrollY.current, height, formSpacing.bottom);
      if (offset !== undefined) scrollRef.current?.scrollTo({ y: offset });
    });
  };

  return (
    <Screen topPadding={topPadding}>
      {/* "padding" también en Android: con la app de borde a borde el sistema puede no reducir la ventana. Si la reduce,
          no suma nada, porque mide lo que el teclado tapa. El offset es lo que hay sobre esta vista. */}
      <KeyboardAvoidingView style={{ flex: 1 }} behavior="padding" keyboardVerticalOffset={topPadding + KEYBOARD_GAP}>
        {/* Desviación: el Figma no define horizontal. Hay poco alto, así que el TopBar se desplaza con el contenido. */}
        {isLandscape ? null : topBar}
        <View style={{ flex: 1 }}>
          <ScrollView
            ref={scrollRef}
            style={{ flex: 1 }}
            scrollEnabled={canScroll}
            showsVerticalScrollIndicator={false}
            keyboardShouldPersistTaps="handled"
            scrollEventThrottle={16}
            onScroll={({ nativeEvent }) => {
              scrollY.current = nativeEvent.contentOffset.y;
            }}
            onLayout={handleScrollLayout}
          >
            <View ref={contentRef} onLayout={handleContentLayout}>
              {isLandscape ? topBar : null}
              <View
                style={{
                  paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
                  paddingTop: formSpacing.top,
                  paddingBottom: formSpacing.bottom,
                  gap: formSpacing.block,
                }}
              >
                {renderBlocks(density)}
              </View>
            </View>
          </ScrollView>
          {canScroll ? <ScrollFade color={colors.bg.app} height={formSpacing.bottom} /> : null}
        </View>
        <View style={{ marginHorizontal: CONTENT_PADDING_HORIZONTAL }}>{action}</View>
      </KeyboardAvoidingView>
    </Screen>
  );
}
