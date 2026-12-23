// Organismo BoardingToast del Figma: aviso del abordaje al leer un QR (variantes "Estado": ok, error).
// Es solo la tarjeta: no se oculta sola ni se posiciona; eso lo hace la pantalla.
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Avatar, Icon } from '@shared/ui/atoms';

import { getBoardingToastLabel } from './organismLabels';

type OkBoardingToast = {
  state: 'ok';
  /** El avatar usa su inicial. */
  name: string;
  /** Por ejemplo "María Torres subió al bus". Puede ocupar 2 líneas. */
  title: string;
  /** Por ejemplo "Asiento 3 · Sistemas de Información". */
  detail: string;
  boardedCount: number;
  capacity: number;
};

type ErrorBoardingToast = {
  state: 'error';
  /** Por ejemplo "QR no válido". */
  title: string;
  /** Por ejemplo "Carnet de otra ruta o reserva vencida". */
  detail: string;
};

export type BoardingToastProps = OkBoardingToast | ErrorBoardingToast;

// Medidas del Figma. Las que coinciden con un token lo usan.
const TOAST_GAP = spacing.md; // 12
const TOAST_PADDING = 14; // no hay token para 14 en espacios
const TEXTS_GAP = spacing['2xs']; // 2
const DETAIL_OPACITY = 0.9;
const COUNTER_RADIUS = 12; // no hay token para 12
const COUNTER_PADDING_VERTICAL = 6;
const COUNTER_PADDING_HORIZONTAL = 10;
// En el Figma el contador mide 70 × 44: ancho mínimo para que no cambie entre "—" y "10/30".
const COUNTER_MIN_WIDTH = 70;
const ERROR_BOX_SIZE = 44;
const ERROR_ICON_SIZE = 22;
// En el estado error el contador no tiene valor.
const EMPTY_COUNTER = '—';

export function BoardingToast(props: BoardingToastProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const isOk = props.state === 'ok';

  // Fondo de la tarjeta, color "on" de sus textos y fondo de las cajas oscuras de cada estado.
  const background = isOk ? colors.status.success : colors.status.danger;
  const foreground = isOk ? colors.status.onSuccess : colors.status.onDanger;
  const strong = isOk ? colors.status.successStrong : colors.status.dangerStrong;

  const toastStyle: ViewStyle = {
    // Ancho del contenedor; el alto lo da el contenido.
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: TOAST_GAP,
    padding: TOAST_PADDING,
    borderRadius: radius.xl, // 28
    backgroundColor: background,
    // Sombra del Figma: 0, 12, desenfoque 48, #1F2687 al 22 % (= elevation3).
    ...elevation.elevation3,
  };

  return (
    <View
      style={toastStyle}
      accessible
      accessibilityRole="alert"
      accessibilityLiveRegion={isOk ? 'polite' : 'assertive'}
      // Frase que lee el lector de pantalla en lugar de cada texto suelto (en error, sin el guion).
      accessibilityLabel={getBoardingToastLabel(props)}
    >
      {props.state === 'ok' ? (
        <Avatar name={props.name} size="md" />
      ) : (
        <View
          style={{
            width: ERROR_BOX_SIZE,
            height: ERROR_BOX_SIZE,
            borderRadius: radius.md, // 14
            backgroundColor: strong,
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Icon name="user-x" size={ERROR_ICON_SIZE} color={foreground} />
        </View>
      )}

      {/* Ocupa el espacio que queda. */}
      <View style={{ flex: 1, gap: TEXTS_GAP }}>
        <Text style={[typography.labelLarge, { color: foreground }]}>{props.title}</Text>
        <Text style={[typography.caption, { color: foreground, opacity: DETAIL_OPACITY }]}>{props.detail}</Text>
      </View>

      <View
        style={{
          minWidth: COUNTER_MIN_WIDTH,
          alignItems: 'center',
          paddingVertical: COUNTER_PADDING_VERTICAL,
          paddingHorizontal: COUNTER_PADDING_HORIZONTAL,
          borderRadius: COUNTER_RADIUS,
          backgroundColor: strong,
        }}
      >
        <Text style={[typography.labelLarge, { color: foreground }]}>
          {props.state === 'ok' ? `${props.boardedCount}/${props.capacity}` : EMPTY_COUNTER}
        </Text>
        <Text style={[typography.overline, { color: foreground }]}>A bordo</Text>
      </View>
    </View>
  );
}
