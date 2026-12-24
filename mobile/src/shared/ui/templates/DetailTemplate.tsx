// Plantilla "Detalle / formulario" del Figma (página Plantillas, marco 390 × 844).
// Bloques: TopBar con atrás, resumen (opcional), contenido o campos y acción principal fija.
// Solo distribuye: cada bloque llega armado por props.
import type { ReactNode } from 'react';
import { ScrollView, View, type ViewStyle } from 'react-native';

import { spacing } from '@shared/theme';

import { Screen } from './Screen';

export type DetailTemplateProps = {
  /** Bloque 1: TopBar con atrás o cabecera, a todo el ancho (ya trae su margen de 24). */
  topBar: ReactNode;
  /** Bloque 2: resumen. Hay formularios sin resumen. */
  summary?: ReactNode;
  /** Bloque 3: contenido o campos. */
  content: ReactNode;
  /** Bloque 4: acción principal, fija abajo. */
  action: ReactNode;
};

// Medidas del Figma (prototipo Estudiante / Detalle de ruta). Las que coinciden con un token lo usan.
const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24: bloques de 342 en 390
const BLOCK_GAP = spacing.lg; // 16
// Igual que Dashboard: TopBar en y = 54 con 64 de alto (termina en 118) y resumen en y = 134.
const CONTENT_PADDING_TOP = spacing.lg; // 16
const CONTENT_PADDING_BOTTOM = spacing.lg; // 16
const ACTION_MARGIN_HORIZONTAL = spacing.xl; // 24
const ACTION_PADDING_TOP = spacing.lg; // 16

// Igual en vertical, cuadrada y horizontal: una columna. En 1:1 y 16:9 el tope de 480 lo da Screen.
export function DetailTemplate({ topBar, summary, content, action }: DetailTemplateProps) {
  // No está en el Figma: la zona central desplaza para que la acción quede fija
  // aunque el contenido no quepa en la pantalla.
  const scrollContentStyle: ViewStyle = {
    paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
    paddingTop: CONTENT_PADDING_TOP,
    paddingBottom: CONTENT_PADDING_BOTTOM,
    gap: BLOCK_GAP,
  };

  const actionStyle: ViewStyle = {
    marginHorizontal: ACTION_MARGIN_HORIZONTAL,
    paddingTop: ACTION_PADDING_TOP,
  };

  return (
    <Screen>
      {topBar}
      {/* No está en el Figma: keyboardShouldPersistTaps="handled" evita que tocar
          el botón con el teclado abierto necesite dos toques. */}
      <ScrollView
        style={{ flex: 1 }}
        contentContainerStyle={scrollContentStyle}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled"
      >
        {summary}
        {content}
      </ScrollView>
      <View style={actionStyle}>{action}</View>
    </Screen>
  );
}
