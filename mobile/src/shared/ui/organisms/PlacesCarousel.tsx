// Organismo PlacesCarousel del Figma: encabezado con enlace y fila desplazable de paradas con foto, nombre y detalle.
// Colores, texto y radios salen del tema.
import { useState } from 'react';
import { Image, Pressable, ScrollView, Text, View, type ImageSourcePropType, type ViewStyle } from 'react-native';

import { useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';

import { getPlacesCarouselItemLabel } from './organismLabels';
import { getPlaceItemWidth, PLACE_ITEMS_GAP } from './placesCarouselMath';

export type PlacesCarouselItem = {
  id: string;
  name: string;
  /** Por ejemplo "4 min a pie". */
  detail: string;
  /** Foto de la parada. Si no llega, se muestra un recuadro neutro con un ícono. */
  image?: ImageSourcePropType;
};

export type PlacesCarouselProps = {
  items: PlacesCarouselItem[];
  /** Por defecto "Paradas cerca de ti". */
  title?: string;
  /** Por defecto "Ver mapa". Solo se muestra si llega onActionPress. */
  actionLabel?: string;
  onActionPress?: () => void;
  /** Si se pasa, cada parada se puede tocar; recibe su id. */
  onItemPress?: (id: string) => void;
};

// Textos del Figma, usados por defecto.
const DEFAULT_TITLE = 'Paradas cerca de ti';
const DEFAULT_ACTION_LABEL = 'Ver mapa';

// Medidas del Figma. Las que coinciden con un token lo usan.
const SECTION_GAP = 10; // no hay token para 10
// Separación entre paradas (10, sin token) y ancho de cada una: en placesCarouselMath.ts.
const ITEM_GAP = 4; // = spacing.xs, pero se deja junto a las otras medidas de la parada
const PHOTO_HEIGHT = 84;
const PHOTO_RADIUS = 16; // no hay token para 16 (radius.md es 14 y radius.lg es 20)
const PLACEHOLDER_ICON_SIZE = 24;
// Misma respuesta al toque que TripCard.
const PRESSED_OPACITY = 0.85;

export function PlacesCarousel({
  items,
  title = DEFAULT_TITLE,
  actionLabel = DEFAULT_ACTION_LABEL,
  onActionPress,
  onItemPress,
}: PlacesCarouselProps) {
  const { colors, typography } = useTheme();
  // Ancho medido del componente; antes de la primera medición, cada parada mide 107 (getPlaceItemWidth(0)).
  const [containerWidth, setContainerWidth] = useState(0);
  const itemWidth = getPlaceItemWidth(containerWidth);

  const photoStyle: ViewStyle = {
    width: itemWidth,
    height: PHOTO_HEIGHT,
    borderRadius: PHOTO_RADIUS,
    overflow: 'hidden',
    // Desviación: en el Figma son fotos reales, que no se incluyen. Sin image, recuadro neutro con ícono.
    backgroundColor: colors.bg.surfaceAlt,
    alignItems: 'center',
    justifyContent: 'center',
  };

  // Ancho fijo y sin encogerse dentro del ScrollView (flexShrink 0 explícito, aunque ya es el valor por defecto en RN).
  const itemStyle: ViewStyle = { width: itemWidth, flexShrink: 0, gap: ITEM_GAP };

  const renderItemContent = (item: PlacesCarouselItem) => (
    <>
      <View style={photoStyle}>
        {item.image ? (
          <Image source={item.image} resizeMode="cover" style={{ width: '100%', height: '100%' }} />
        ) : (
          <Icon name="map-pin" size={PLACEHOLDER_ICON_SIZE} color={colors.text.muted} />
        )}
      </View>
      <Text numberOfLines={1} style={[typography.labelSmall, { color: colors.text.primary }]}>
        {item.name}
      </Text>
      <Text numberOfLines={1} style={[typography.caption, { color: colors.text.muted }]}>
        {item.detail}
      </Text>
    </>
  );

  return (
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    <View
      style={{ alignSelf: 'stretch', gap: SECTION_GAP }}
      onLayout={(event) => setContainerWidth(event.nativeEvent.layout.width)}
    >
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline' }}>
        <Text accessibilityRole="header" style={[typography.titleMedium, { color: colors.text.primary }]}>
          {title}
        </Text>
        {onActionPress ? (
          <Pressable
            onPress={onActionPress}
            accessibilityRole="link"
            style={({ pressed }) => (pressed ? { opacity: PRESSED_OPACITY } : null)}
          >
            <Text style={[typography.labelSmall, { color: colors.brand.primary }]}>{actionLabel}</Text>
          </Pressable>
        ) : null}
      </View>

      {/* Con la lista vacía solo se muestra el encabezado. */}
      {items.length > 0 ? (
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: PLACE_ITEMS_GAP }}>
          {items.map((item) => {
            // Frase que lee el lector de pantalla en lugar de cada texto suelto.
            const a11yLabel = getPlacesCarouselItemLabel(item);
            return onItemPress ? (
              <Pressable
                key={item.id}
                onPress={() => onItemPress(item.id)}
                accessibilityRole="button"
                accessibilityLabel={a11yLabel}
                style={({ pressed }) => [itemStyle, pressed && { opacity: PRESSED_OPACITY }]}
              >
                {renderItemContent(item)}
              </Pressable>
            ) : (
              <View key={item.id} style={itemStyle} accessible accessibilityLabel={a11yLabel}>
                {renderItemContent(item)}
              </View>
            );
          })}
        </ScrollView>
      ) : null}
    </View>
  );
}
