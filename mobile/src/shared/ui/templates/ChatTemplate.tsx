// Plantilla "Chat del asistente" del Figma (página Plantillas).
// Bloques: TopBar, contexto de Kuntur (opcional), conversación, respuestas rápidas (opcional)
// y ChatInput fijo. Solo distribuye: cada bloque llega armado por props.
import type { ReactNode } from 'react';
import { KeyboardAvoidingView, Platform, View, type ViewStyle } from 'react-native';

import { spacing } from '@shared/theme';

import { Screen } from './Screen';

export type ChatTemplateProps = {
  /** TopBar del asistente, a todo el ancho (ya trae su margen de 24). */
  topBar: ReactNode;
  /** Contexto: qué puede hacer Kuntur. Puede no aparecer. */
  context?: ReactNode;
  /**
   * Conversación. Debe ser un FlatList o ScrollView, que ya desplaza:
   * la plantilla no la envuelve en un ScrollView.
   */
  conversation: ReactNode;
  /** Respuestas rápidas con chips. Puede no aparecer. */
  quickReplies?: ReactNode;
  /** ChatInput, fijo abajo. */
  input: ReactNode;
};

// Medidas del Figma (prototipo Estudiante / Asistente de rutas). Las que coinciden con un token lo usan.
const CONTENT_MARGIN_HORIZONTAL = spacing.xl; // 24: bloques de 345 en 393
// El prototipo usa 14 entre bloques; no hay token para 14.
const SECTION_GAP = 14;

// Igual en vertical, cuadrada y horizontal: una columna. En 1:1 y 16:9 el tope de 480 lo da Screen.
// Los 34 de abajo, bajo el ChatInput, los da Screen.
export function ChatTemplate({ topBar, context, conversation, quickReplies, input }: ChatTemplateProps) {
  // Los bloques que no vienen no se dibujan, así el gap no deja huecos.
  const columnStyle: ViewStyle = {
    flex: 1,
    gap: SECTION_GAP,
  };

  const blockStyle: ViewStyle = {
    marginHorizontal: CONTENT_MARGIN_HORIZONTAL,
  };

  // La conversación no va dentro de un ScrollView: quien usa la plantilla pasa su FlatList
  // o ScrollView, que ya desplaza. Ocupa el espacio que dejan los bloques fijos.
  const conversationStyle: ViewStyle = {
    flex: 1,
    paddingHorizontal: CONTENT_MARGIN_HORIZONTAL,
  };

  return (
    <Screen>
      {/* No está en el Figma: sin KeyboardAvoidingView el teclado tapa el ChatInput.
          En Android no hace falta comportamiento: Expo ya redimensiona la ventana. */}
      <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
        <View style={columnStyle}>
          {topBar}
          {context ? <View style={blockStyle}>{context}</View> : null}
          <View style={conversationStyle}>{conversation}</View>
          {quickReplies ? <View style={blockStyle}>{quickReplies}</View> : null}
          <View style={blockStyle}>{input}</View>
        </View>
      </KeyboardAvoidingView>
    </Screen>
  );
}
