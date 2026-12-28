// Organismo PermissionIllustration del Figma: ilustración de un permiso (ubicación, cámara, teléfono o
// notificaciones) en estado "solicitar" o "denegado". Círculos, núcleo con el ícono e insignia; sin texto.
// Colores y sombras salen del tema.
import { View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { useTheme } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

import { getPermissionIllustrationLabel } from './organismLabels';

export type PermissionKind = 'location' | 'camera' | 'phone' | 'notifications';
export type PermissionState = 'request' | 'denied';

export type PermissionIllustrationProps = {
  permission: PermissionKind;
  state: PermissionState;
  /** Tamaño del conjunto; por defecto 220, como en el catálogo. */
  size?: number;
};

// Ícono del núcleo según el permiso (el mismo en los dos estados). Es un mapa trivial: se queda aquí.
const PERMISSION_ICONS: Record<PermissionKind, IconName> = {
  location: 'map-pin',
  camera: 'camera',
  phone: 'phone',
  notifications: 'bell',
};

// Medidas del Figma (cuadro de 220). No hay tokens para ellas.
const SIZE = 220;
const OUTER_OPACITY = 0.6;
const MIDDLE_SIZE = 168;
const MIDDLE_OFFSET = 26;
const CORE_SIZE = 112;
const CORE_OFFSET = 54;
const CORE_RADIUS = 36;
const CORE_ICON_SIZE = 52;
const CORE_SHADOW_OFFSET_Y = 12;
const CORE_SHADOW_BLUR_REQUEST = 32;
const BADGE_SIZE = 44;
const BADGE_LEFT = 150;
const BADGE_TOP = 40;
const BADGE_BORDER_WIDTH = 4;
const BADGE_ICON_SIZE = 22;
const BADGE_SHADOW_OFFSET_Y = 8;
const BADGE_SHADOW_BLUR = 32;
// Degradado del núcleo en "solicitar": diagonal, con 3 paradas.
const CORE_GRADIENT_START = { x: 0, y: 0 };
const CORE_GRADIENT_END = { x: 1, y: 1 };
const CORE_GRADIENT_LOCATIONS = [0, 0.6, 1] as const;

// La sombra del núcleo en "denegado" es la del Figma: 0, 12, desenfoque 48, #1F2687 al 22 % (= elevation3).
// Desviación aproximada: solo la sombra del núcleo en "solicitar" y la de la insignia usan el color del tema
// (brand.primary). El Figma no deja leer su opacidad (solo color, desenfoque y desplazamiento); se toman las de
// los tokens con el mismo desplazamiento y desenfoque: glowPrimary (0, 12, 32) está al 35 % y elevation2
// (0, 8, 32) al 10 %. No se usan esos tokens tal cual porque su color es azul fijo, y en modo oscuro
// brand.primary es amarillo.
const CORE_SHADOW_OPACITY = 0.35;
const BADGE_SHADOW_OPACITY = 0.1;

// Agrega opacidad a un color #RRGGBB del tema (formato #RRGGBBAA, como en elevation.ts).
function withOpacity(color: string, opacity: number): string {
  const alpha = Math.round(opacity * 255)
    .toString(16)
    .padStart(2, '0')
    .toUpperCase();
  return `${color.slice(0, 7)}${alpha}`;
}

export function PermissionIllustration({ permission, state, size = SIZE }: PermissionIllustrationProps) {
  const { colors, elevation } = useTheme();
  const denied = state === 'denied';

  const circleColor = denied ? colors.accent.soft : colors.brand.soft;

  const circle = (size: number, offset: number): ViewStyle => ({
    position: 'absolute',
    left: offset,
    top: offset,
    width: size,
    height: size,
    borderRadius: size / 2,
    backgroundColor: circleColor,
  });

  // Capa exterior del núcleo: sombra y radio. El degradado va dentro, recortado (dos capas, como en TripCard).
  const coreStyle: ViewStyle = {
    position: 'absolute',
    left: CORE_OFFSET,
    top: CORE_OFFSET,
    width: CORE_SIZE,
    height: CORE_SIZE,
    borderRadius: CORE_RADIUS,
    backgroundColor: denied ? colors.status.warning : undefined,
    // En Android, boxShadow (nueva arquitectura) sí admite color y desenfoque: no hace falta aproximar con elevation.
    ...(denied
      ? elevation.elevation3
      : {
          boxShadow: [
            {
              offsetX: 0,
              offsetY: CORE_SHADOW_OFFSET_Y,
              blurRadius: CORE_SHADOW_BLUR_REQUEST,
              spreadDistance: 0,
              color: withOpacity(colors.brand.primary, CORE_SHADOW_OPACITY),
            },
          ],
        }),
  };

  const coreFill: ViewStyle = {
    flex: 1,
    borderRadius: CORE_RADIUS,
    overflow: 'hidden',
    alignItems: 'center',
    justifyContent: 'center',
  };

  const coreIcon = <Icon name={PERMISSION_ICONS[permission]} size={CORE_ICON_SIZE} color={denied ? colors.status.onWarning : colors.text.onBrand} />;

  const badgeStyle: ViewStyle = {
    position: 'absolute',
    left: BADGE_LEFT,
    top: BADGE_TOP,
    width: BADGE_SIZE,
    height: BADGE_SIZE,
    borderRadius: BADGE_SIZE / 2,
    borderWidth: BADGE_BORDER_WIDTH,
    borderColor: colors.bg.surface,
    backgroundColor: denied ? colors.bg.surface : colors.status.warning,
    alignItems: 'center',
    justifyContent: 'center',
    boxShadow: [
      {
        offsetX: 0,
        offsetY: BADGE_SHADOW_OFFSET_Y,
        blurRadius: BADGE_SHADOW_BLUR,
        spreadDistance: 0,
        color: withOpacity(colors.brand.primary, BADGE_SHADOW_OPACITY),
      },
    ],
  };

  return (
    // Un solo elemento accesible: las capas internas no se leen por separado.
    <View
      style={{ width: size, height: size }}
      accessible
      accessibilityRole="image"
      accessibilityLabel={getPermissionIllustrationLabel(permission, state)}
    >
      <View
        style={{
          position: 'absolute',
          width: SIZE,
          height: SIZE,
          left: (size - SIZE) / 2,
          top: (size - SIZE) / 2,
          transform: [{ scale: size / SIZE }],
        }}
        accessibilityElementsHidden
        importantForAccessibility="no-hide-descendants"
      >
        <View style={[circle(SIZE, 0), { opacity: OUTER_OPACITY }]} />
        <View style={circle(MIDDLE_SIZE, MIDDLE_OFFSET)} />

        <View style={coreStyle}>
          {denied ? (
            <View style={coreFill}>{coreIcon}</View>
          ) : (
            <LinearGradient
              colors={[colors.brand.deep, colors.brand.primary, colors.status.info]}
              locations={CORE_GRADIENT_LOCATIONS}
              start={CORE_GRADIENT_START}
              end={CORE_GRADIENT_END}
              style={coreFill}
            >
              {coreIcon}
            </LinearGradient>
          )}
        </View>

        {/* La insignia va después del núcleo para dibujarse por encima. */}
        <View style={badgeStyle}>
          {denied ? (
            <Icon name="x" size={BADGE_ICON_SIZE} color={colors.status.warningStrong} />
          ) : (
            <Icon name="shield-check" size={BADGE_ICON_SIZE} color={colors.status.onWarning} />
          )}
        </View>
      </View>
    </View>
  );
}
