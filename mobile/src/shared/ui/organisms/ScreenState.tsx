// Organismo ScreenState del Figma: aviso de pantalla vacía, con error, sin conexión o sin ubicación (variantes "Estado").
// Ilustración con un ícono, título, mensaje y un botón opcional. Colores, texto y sombra salen del tema.
import { Text, View, type ViewStyle } from 'react-native';

import { useTheme, type ColorTokens } from '@shared/theme';
import { Button, Icon } from '@shared/ui/atoms';

import { getScreenStateConfig, type ScreenStateKind } from './screenStateConfig';

export type ScreenStateProps = {
  state: ScreenStateKind;
  /** Por defecto, el título del Figma para el estado (por ejemplo "Aún no tienes reservas"). */
  title?: string;
  /** Por defecto, el mensaje del Figma para el estado. */
  message?: string;
  /** Por defecto, el texto del Figma para el estado (por ejemplo "Ver rutas"). */
  actionLabel?: string;
  /** El botón solo se muestra si llega (en el Figma siempre aparece). */
  onActionPress?: () => void;
  /** Solo en offline: hora de los horarios guardados, por ejemplo "06:20". Si no llega, el mensaje va sin hora. */
  savedAt?: string;
};

// Medidas del Figma que no tienen token en el tema.
const CONTAINER_GAP = 14;
const CONTAINER_PADDING_VERTICAL = 28;
const CONTAINER_PADDING_HORIZONTAL = 20;
const ILLUSTRATION_SIZE = 112;
const INNER_CIRCLE_SIZE = 64;
const ICON_SIZE = 32;

type StateColors = { background: string; icon: string };

// Fondo de la ilustración y color del ícono de cada estado.
function getStateColors(state: ScreenStateKind, colors: ColorTokens): StateColors {
  switch (state) {
    case 'empty':
      return { background: colors.brand.soft, icon: colors.brand.primary };
    case 'error':
      return { background: colors.status.dangerSoft, icon: colors.status.danger };
    case 'offline':
      return { background: colors.status.warningSoft, icon: colors.status.warningStrong };
    case 'location':
      return { background: colors.status.infoSoft, icon: colors.status.info };
  }
}

export function ScreenState({ state, title, message, actionLabel, onActionPress, savedAt }: ScreenStateProps) {
  const { colors, typography, elevation } = useTheme();
  const config = getScreenStateConfig(state, savedAt);
  const stateColors = getStateColors(state, colors);

  const containerStyle: ViewStyle = {
    // Ancho del contenedor; sin fondo propio.
    alignSelf: 'stretch',
    alignItems: 'center',
    gap: CONTAINER_GAP,
    paddingVertical: CONTAINER_PADDING_VERTICAL,
    paddingHorizontal: CONTAINER_PADDING_HORIZONTAL,
  };

  // Círculos perfectos: el radio es la mitad del lado. Contenido centrado.
  const illustrationStyle: ViewStyle = {
    width: ILLUSTRATION_SIZE,
    height: ILLUSTRATION_SIZE,
    borderRadius: ILLUSTRATION_SIZE / 2,
    backgroundColor: stateColors.background,
    alignItems: 'center',
    justifyContent: 'center',
  };

  const innerCircleStyle: ViewStyle = {
    width: INNER_CIRCLE_SIZE,
    height: INNER_CIRCLE_SIZE,
    borderRadius: INNER_CIRCLE_SIZE / 2,
    backgroundColor: colors.bg.surface,
    alignItems: 'center',
    justifyContent: 'center',
    // Sombra del Figma: 0, 8, desenfoque 32, #0033A0 al 10 % (= elevation2).
    ...elevation.elevation2,
  };

  return (
    <View style={containerStyle}>
      <View style={illustrationStyle}>
        <View style={innerCircleStyle}>
          <Icon name={config.icon} size={ICON_SIZE} color={stateColors.icon} />
        </View>
      </View>

      <Text accessibilityRole="header" style={[typography.titleLarge, { color: colors.text.primary, textAlign: 'center' }]}>
        {title ?? config.title}
      </Text>

      {/* Ocupa el ancho disponible. */}
      <Text style={[typography.bodyMedium, { alignSelf: 'stretch', color: colors.text.muted, textAlign: 'center' }]}>
        {message ?? config.message}
      </Text>

      {/* Desviación del Figma: el botón solo aparece si hay qué hacer al tocarlo. */}
      {onActionPress && (
        // Envuelto en un View: Button en tamaño md se alinea a la izquierda (alignSelf flex-start)
        // y le gana al centrado del padre. El View sí se centra y mide lo mismo que el botón.
        <View>
          <Button
            label={actionLabel ?? config.actionLabel}
            onPress={onActionPress}
            variant={config.buttonVariant}
            size="md"
            icon={config.buttonIcon}
          />
        </View>
      )}
    </View>
  );
}
