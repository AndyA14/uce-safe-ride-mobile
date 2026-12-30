// Organismo DriverCard del Figma: tarjeta del conductor sobre un degradado de marca, con foto, etiqueta de verificado,
// nombre, calificación y un detalle. Colores, texto, radio y sombra salen del tema (también en modo oscuro).
import { Text, View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import Svg, { Circle, Defs, RadialGradient, Stop } from 'react-native-svg';

import { spacing, useTheme } from '@shared/theme';
import { Avatar, Icon } from '@shared/ui/atoms';

import { getFilledStarCount, getRatingText, STAR_COUNT } from './driverRating';
import { getDriverCardLabel } from './organismLabels';

export type DriverCardProps = {
  name: string;
  /** De 0 a 5, por ejemplo 4.9. Si no es un número finito, no se muestra y no se rellena ninguna estrella. */
  rating: number;
  reviewCount: number;
  /** Texto pequeño de abajo, por ejemplo "Licencia tipo D · 6 años en la UCE". Puede tener varias líneas ("\n"). */
  detail: string;
  /** Si es true, se muestra la etiqueta "Conductor verificado". */
  verified?: boolean;
  /** De 1 (espacios del Figma, por defecto) a 0 (los mínimos), para pantallas bajas. Los textos y la foto no cambian. */
  density?: number;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_GAP = 10; // no hay token para 10
const CARD_PADDING_TOP = spacing.xl; // 24
const CARD_PADDING_SIDES = 20; // no hay token para 20 (también abajo)
// Mínimos propios, con density = 0.
const CARD_GAP_MIN = 6;
const CARD_PADDING_TOP_MIN = spacing.lg; // 16
const CARD_PADDING_BOTTOM_MIN = 14;
/** Cuánto baja la tarjeta entre density 1 y 0: sus dos rellenos y las 4 separaciones entre sus 5 partes. */
export const DRIVER_CARD_SAVINGS =
  CARD_PADDING_TOP - CARD_PADDING_TOP_MIN + CARD_PADDING_SIDES - CARD_PADDING_BOTTOM_MIN + 4 * (CARD_GAP - CARD_GAP_MIN);
// Degradado del Figma: paradas en 0 %, 60 % y 100 %; start y end equivalen a su ángulo.
const GRADIENT_LOCATIONS = [0, 0.6, 1] as const;
const GRADIENT_START = { x: 0.08, y: -0.06 };
const GRADIENT_END = { x: 0.68, y: 0.74 };
// Círculo decorativo: 260 × 260, arriba a la derecha; la tarjeta lo recorta.
const GLOW_SIZE = 260;
const GLOW_LEFT = 180;
const GLOW_TOP = -120;
// En el Figma tiene desenfoque de capa de 40. Se imita con un degradado radial: color lleno hasta
// (130 − 40) / 130 ≈ 0.69 del radio y de ahí se desvanece hasta transparente en el borde.
const GLOW_SOLID_UNTIL = 0.69;
const PHOTO_SIZE = 96;
const PHOTO_RADIUS = 32; // no hay token para 32
const PHOTO_BORDER_WIDTH = 3;
const VERIFIED_GAP = 6;
const VERIFIED_PADDING_VERTICAL = 5;
const VERIFIED_PADDING_HORIZONTAL = 10;
const VERIFIED_ICON_SIZE = 14;
const RATING_GAP = 3;
const STAR_SIZE = 16;
const DETAIL_OPACITY = 0.8;

export function DriverCard(props: DriverCardProps) {
  const { name, rating, reviewCount, detail, verified = false, density = 1 } = props;
  const { colors, typography, radius, elevation } = useTheme();
  const { start, middle, end, glow } = colors.driverCard;
  const mix = (min: number, figma: number) => min + (figma - min) * density;
  const filledStars = getFilledStarCount(rating);

  // Dos capas: la exterior lleva sombra y radio, sin recortar (el recorte podría cortar la sombra);
  // la interior (el degradado) lleva el mismo radio y recorta el contenido, como el círculo decorativo.
  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    borderRadius: radius['2xl'], // 40
    // Sombra del Figma: 0, 12, desenfoque 48, #1F2687 al 22 % (= elevation3).
    ...elevation.elevation3,
  };

  const contentStyle: ViewStyle = {
    alignItems: 'center',
    gap: mix(CARD_GAP_MIN, CARD_GAP),
    paddingTop: mix(CARD_PADDING_TOP_MIN, CARD_PADDING_TOP),
    paddingHorizontal: CARD_PADDING_SIDES,
    paddingBottom: mix(CARD_PADDING_BOTTOM_MIN, CARD_PADDING_SIDES),
    borderRadius: radius['2xl'], // 40
    overflow: 'hidden',
  };

  return (
    <View
      style={cardStyle}
      accessible
      // Frase que lee el lector de pantalla en lugar de cada texto suelto.
      accessibilityLabel={getDriverCardLabel({ name, rating, reviewCount, verified, detail })}
    >
      <LinearGradient
        colors={[start, middle, end]}
        locations={GRADIENT_LOCATIONS}
        start={GRADIENT_START}
        end={GRADIENT_END}
        style={contentStyle}
      >
        {/* Desviación del Figma: el desenfoque de capa se imita con un degradado radial (ver GLOW_SOLID_UNTIL),
            porque React Native no lo dibuja igual en todos los teléfonos. Va primero para quedar detrás. */}
        <Svg
          width={GLOW_SIZE}
          height={GLOW_SIZE}
          pointerEvents="none"
          style={{ position: 'absolute', left: GLOW_LEFT, top: GLOW_TOP }}
        >
          <Defs>
            <RadialGradient id="driverCardGlow" cx="50%" cy="50%" r="50%">
              <Stop offset={0} stopColor={glow} stopOpacity={1} />
              <Stop offset={GLOW_SOLID_UNTIL} stopColor={glow} stopOpacity={1} />
              <Stop offset={1} stopColor={glow} stopOpacity={0} />
            </RadialGradient>
          </Defs>
          <Circle cx={GLOW_SIZE / 2} cy={GLOW_SIZE / 2} r={GLOW_SIZE / 2} fill="url(#driverCardGlow)" />
        </Svg>

        {/* Foto: marco amarillo de 3 hacia adentro y el avatar centrado. */}
        <View
          style={{
            width: PHOTO_SIZE,
            height: PHOTO_SIZE,
            borderRadius: PHOTO_RADIUS,
            borderWidth: PHOTO_BORDER_WIDTH,
            borderColor: colors.status.warning,
            backgroundColor: glow,
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          {/* Los mismos azules de la tarjeta: en oscuro, el degradado de la marca pasa por amarillo. */}
          <Avatar name={name} size="lg" gradient={[end, middle]} />
        </View>

        {/* View propio: Badge no tiene este tono (fondo verde lleno). */}
        {verified && (
          <View
            style={{
              flexDirection: 'row',
              alignItems: 'center',
              gap: VERIFIED_GAP,
              paddingVertical: VERIFIED_PADDING_VERTICAL,
              paddingHorizontal: VERIFIED_PADDING_HORIZONTAL,
              borderRadius: radius.full,
              backgroundColor: colors.status.success,
            }}
          >
            <Icon name="shield-check" size={VERIFIED_ICON_SIZE} color={colors.status.onSuccess} />
            <Text style={[typography.overline, { color: colors.status.onSuccess }]}>Conductor verificado</Text>
          </View>
        )}

        {/* Desviación mínima del Figma: centrado también si el nombre pasa a dos líneas. */}
        <Text style={[typography.displayLarge, { color: colors.text.onBrand, textAlign: 'center' }]}>{name}</Text>

        <View style={{ flexDirection: 'row', alignItems: 'center', gap: RATING_GAP }}>
          {Array.from({ length: STAR_COUNT }, (_, index) => (
            <Icon
              key={index}
              name="star"
              size={STAR_SIZE}
              color={colors.status.warning}
              // Rellenas según la calificación redondeada; las demás solo con borde.
              fill={index < filledStars ? colors.status.warning : undefined}
            />
          ))}
          <Text style={[typography.labelMedium, { color: colors.text.onBrand }]}>
            {getRatingText(rating, reviewCount)}
          </Text>
        </View>

        <Text style={[typography.caption, { color: colors.text.onBrand, opacity: DETAIL_OPACITY }]}>{detail}</Text>
      </LinearGradient>
    </View>
  );
}
