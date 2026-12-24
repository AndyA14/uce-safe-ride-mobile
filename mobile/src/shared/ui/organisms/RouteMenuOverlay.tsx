// Organismo RouteMenuOverlay del Figma (frame Overlay/Menú de ruta): velo a pantalla completa
// con la tarjeta de la ruta arriba y el menú de acciones debajo, centrados en vertical.
// Tocar el velo o el botón atrás de Android cierra (onClose). Cada acción solo llama a su
// callback: quien usa el overlay decide si además lo cierra.
import type { ReactNode } from 'react';
import { Modal, Pressable, ScrollView, StyleSheet, View, useWindowDimensions } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { ActionMenu, type ActionMenuOption } from '@shared/ui/molecules';

import { getRouteMenuContentWidth } from './routeMenuOverlayLayout';

export type RouteMenuOverlayProps = {
  visible: boolean;
  /** Tarjeta de la ruta, por ejemplo un TripCard. */
  tripCard: ReactNode;
  onClose: () => void;
  onFavorite: () => void;
  onReminder: () => void;
  onViewStops: () => void;
  onShare: () => void;
};

// Textos del Figma, en su orden.
const LABELS = {
  favorite: 'Marcar como favorita',
  reminder: 'Crear recordatorio',
  viewStops: 'Ver paradas de la ruta',
  share: 'Compartir ruta',
};
// No está en el Figma: etiqueta del velo para el lector de pantalla.
const CLOSE_ACCESSIBILITY_LABEL = 'Cerrar menú';

// Medidas del Figma. Las que coinciden con un token lo usan.
// El ancho (345 en 393, 24 por lado) lo da getRouteMenuContentWidth.
const CONTENT_GAP = spacing.md; // 12: entre la tarjeta y el menú
// Desviación del Figma: relleno arriba y abajo para que, al desplazarse, el contenido no quede
// pegado a los bordes. Igual que el margen lateral.
const CONTENT_PADDING_VERTICAL = spacing.xl; // 24

export function RouteMenuOverlay({
  visible,
  tripCard,
  onClose,
  onFavorite,
  onReminder,
  onViewStops,
  onShare,
}: RouteMenuOverlayProps) {
  const { colors } = useTheme();
  const { width } = useWindowDimensions();

  const options: ActionMenuOption[] = [
    { icon: 'star', label: LABELS.favorite, onPress: onFavorite },
    { icon: 'bell', label: LABELS.reminder, onPress: onReminder },
    { icon: 'map-pin', label: LABELS.viewStops, onPress: onViewStops },
    { icon: 'navigation-2', label: LABELS.share, onPress: onShare },
  ];

  return (
    // No está en el Figma (no define animación): el overlay entra y sale con un fundido corto.
    // statusBarTranslucent y navigationBarTranslucent: en Android el velo cubre también las barras del sistema.
    <Modal
      visible={visible}
      transparent
      animationType="fade"
      statusBarTranslucent
      navigationBarTranslucent
      onRequestClose={onClose}
    >
      {/* Velo del Figma: #001A57 al 45 % (= bg.scrim). Tocarlo cierra. */}
      <Pressable
        style={[StyleSheet.absoluteFill, { backgroundColor: colors.bg.scrim }]}
        onPress={onClose}
        accessibilityRole="button"
        accessibilityLabel={CLOSE_ACCESSIBILITY_LABEL}
      />
      {/* Desviación del Figma (solo define vertical): en horizontal el contenido no pasa de 480 y,
          si no cabe en alto, se desplaza. flexGrow lo mantiene centrado cuando sí cabe. */}
      <ScrollView
        style={StyleSheet.absoluteFill}
        contentContainerStyle={{ flexGrow: 1 }}
        showsVerticalScrollIndicator={false}
      >
        {/* El ScrollView tapa el velo: tocar el espacio libre alrededor del contenido también cierra.
            accessible={false}: el lector de pantalla llega a la tarjeta y al menú (cerrar lo da el velo). */}
        <Pressable
          accessible={false}
          onPress={onClose}
          style={{
            flexGrow: 1,
            justifyContent: 'center',
            alignItems: 'center',
            paddingVertical: CONTENT_PADDING_VERTICAL,
          }}
        >
          {/* Toma los toques sobre la tarjeta y el menú para que no cierren el overlay. */}
          <View
            onStartShouldSetResponder={() => true}
            style={{ width: getRouteMenuContentWidth(width), gap: CONTENT_GAP }}
          >
            {tripCard}
            <ActionMenu options={options} />
          </View>
        </Pressable>
      </ScrollView>
    </Modal>
  );
}
