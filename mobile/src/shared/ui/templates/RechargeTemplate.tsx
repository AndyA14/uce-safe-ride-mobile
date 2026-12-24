// Plantilla "Recarga y saldo" del Figma (página Plantillas, marco 390 × 844).
// Bloques: TopBar con atrás, saldo o monto, punto de recarga / método / movimientos,
// aviso de cuándo se acredita o descuenta (opcional) y acción principal fija (opcional).
// Solo distribuye: cada bloque llega armado por props.
import type { ReactNode } from 'react';
import { ScrollView, View, type ViewStyle } from 'react-native';

import { spacing } from '@shared/theme';

import { Screen } from './Screen';

export type RechargeTemplateProps = {
  /** Bloque 1: TopBar con atrás. */
  topBar: ReactNode;
  /** Bloque 2: saldo actual o monto a recargar. */
  balance: ReactNode;
  /** Bloque 3: punto de recarga, método o movimientos. */
  content: ReactNode;
  /** Bloque 4: aviso de cuándo se acredita o descuenta. Puede no aparecer. */
  notice?: ReactNode;
  /** Bloque 5: acción principal, fija abajo. Mi saldo no tiene botón. */
  action?: ReactNode;
};

// Medidas del Figma (prototipo Estudiante / Mi saldo, Recargar saldo, Reservar con saldo
// y Recarga en efectivo). Las que coinciden con un token lo usan.
const CONTENT_PADDING_HORIZONTAL = spacing.xl; // 24: bloques de 342 en 390
// El prototipo usa 18 entre bloques y no el spacing.lg de 16; no hay token para 18.
const SECTION_GAP = 18;
const TOP_BAR_MARGIN_HORIZONTAL = spacing.xl; // 24
const ACTION_MARGIN_HORIZONTAL = spacing.xl; // 24

// Igual en vertical, cuadrada y horizontal: una columna. En 1:1 y 16:9 el tope de 480 lo da Screen.
export function RechargeTemplate({ topBar, balance, content, notice, action }: RechargeTemplateProps) {
  // No está en el Figma: la zona central desplaza para que la acción quede fija
  // aunque el contenido no quepa en la pantalla.
  const scrollContentStyle: ViewStyle = {
    paddingHorizontal: CONTENT_PADDING_HORIZONTAL,
    paddingTop: SECTION_GAP,
    paddingBottom: SECTION_GAP,
    gap: SECTION_GAP,
  };

  const actionStyle: ViewStyle = {
    marginHorizontal: ACTION_MARGIN_HORIZONTAL,
    paddingTop: SECTION_GAP,
  };

  return (
    <Screen>
      {/* El TopBar ya trae 24 internos, así que el botón queda a 48 del borde, como en
          Mi saldo, Recargar saldo, Reservar con saldo y Recarga en efectivo del prototipo
          aprobado. En Asistente de rutas el TopBar va a todo el ancho (inconsistencia del
          propio prototipo, pregunta abierta para el equipo). */}
      <View style={{ marginHorizontal: TOP_BAR_MARGIN_HORIZONTAL }}>{topBar}</View>
      {/* No está en el Figma: keyboardShouldPersistTaps="handled" evita que tocar
          el botón con el teclado abierto necesite dos toques. */}
      <ScrollView
        style={{ flex: 1 }}
        contentContainerStyle={scrollContentStyle}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled"
      >
        {balance}
        {content}
        {notice}
      </ScrollView>
      {action ? <View style={actionStyle}>{action}</View> : null}
    </Screen>
  );
}
