// Organismo DigitalCard del Figma: carnet digital del estudiante sobre un degradado de marca,
// con el logo de la UCE, el nombre de la app, un cuadro para el QR, y el nombre, carrera e identificación.
import type { ReactNode } from 'react';
import { Text, View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { brand } from '@shared/config/brand';
import { useTheme } from '@shared/theme';
import { Icon, Logo } from '@shared/ui/atoms';

import { getDigitalCardLabel } from './organismLabels';

export type DigitalCardProps = {
  name: string;
  career: string;
  /** Ya enmascarada, por ejemplo "1750XXXXXX": el componente no enmascara ni formatea. */
  idLabel: string;
  /**
   * Desviación del Figma (allí es solo un ícono de marcador): si llega, reemplaza al ícono dentro del cuadro QR.
   * Debe ser un componente (por ejemplo el QR dibujado), no texto suelto: un texto fuera de <Text> da error.
   */
  qr?: ReactNode;
  /**
   * Por defecto "Código QR del carnet". Decisión: la tarjeta es un solo elemento para el lector de pantalla,
   * así que este texto es la última parte de su frase y no un label propio del cuadro QR.
   */
  qrAccessibilityLabel?: string;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_MIN_HEIGHT = 210;
const CARD_PADDING = 20; // no hay token para 20
const CARD_GAP = 10; // no hay token para 10
// Mismo ángulo que NextStopBanner y DriverCard (allí las constantes no están exportadas).
const GRADIENT_START = { x: 0.08, y: -0.06 };
const GRADIENT_END = { x: 0.68, y: 0.74 };
const TOP_ROW_GAP = 10; // no hay token para 10
const LOGO_SIZE = 40;
const QR_BOX_SIZE = 64;
const QR_BOX_RADIUS = 12; // no hay token para 12
// Un QR siempre va oscuro sobre blanco, también en modo oscuro: por eso no sale del tema.
const QR_BACKGROUND_COLOR = '#FFFFFF';
const QR_ICON_SIZE = 48;
const CAPTION_OPACITY = 0.8;
// Overline tiene interlineado 12 con letra 13: en Android recorta los trazos bajos (la "g").
// Se agranda el área del texto con padding y se devuelve con margen negativo: no cambia el diseño
// (mismo arreglo que StatTile).
const OVERLINE_CLIP_FIX = 4;
const DEFAULT_QR_ACCESSIBILITY_LABEL = 'Código QR del carnet';

export function DigitalCard({
  name,
  career,
  idLabel,
  qr,
  qrAccessibilityLabel = DEFAULT_QR_ACCESSIBILITY_LABEL,
}: DigitalCardProps) {
  const { colors, typography, radius, elevation } = useTheme();

  // Una sola capa: no recorta hijos, así que la sombra no se corta.
  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    minHeight: CARD_MIN_HEIGHT,
    padding: CARD_PADDING,
    gap: CARD_GAP,
    borderRadius: radius.xl, // 28
    // Sombra del Figma: 0, 12, desenfoque 32, #0033A0 al 35 % (= glowPrimary).
    ...elevation.glowPrimary,
  };

  const a11yLabel = getDigitalCardLabel({
    appName: brand.appName,
    name,
    career,
    idLabel,
    qrLabel: qrAccessibilityLabel,
  });

  return (
    // Decisión: un solo elemento para el lector de pantalla. El logo y el cuadro QR quedan dentro, sin label propio.
    <LinearGradient
      colors={[colors.brand.primary, colors.brand.deep]}
      start={GRADIENT_START}
      end={GRADIENT_END}
      style={cardStyle}
      accessible
      accessibilityLabel={a11yLabel}
    >
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: TOP_ROW_GAP }}>
        <Logo size={LOGO_SIZE} />

        {/* Ocupa el espacio que queda; sin separación entre los dos textos. */}
        <View style={{ flex: 1 }}>
          <Text
            style={[
              typography.overline,
              { color: colors.status.warning, paddingBottom: OVERLINE_CLIP_FIX, marginBottom: -OVERLINE_CLIP_FIX },
            ]}
          >
            Carnet digital
          </Text>
          <Text style={[typography.labelLarge, { color: colors.text.onBrand }]}>{brand.appName}</Text>
        </View>

        <View
          style={{
            width: QR_BOX_SIZE,
            height: QR_BOX_SIZE,
            borderRadius: QR_BOX_RADIUS,
            backgroundColor: QR_BACKGROUND_COLOR,
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          {qr ?? <Icon name="qr-code" size={QR_ICON_SIZE} color={colors.brand.deep} />}
        </View>
      </View>

      {/* marginTop 'auto': el espacio sobrante queda arriba y los textos de abajo, pegados al fondo. */}
      <Text numberOfLines={1} style={[typography.titleLarge, { marginTop: 'auto', color: colors.text.onBrand }]}>
        {name}
      </Text>
      <Text numberOfLines={1} style={[typography.caption, { color: colors.text.onBrand, opacity: CAPTION_OPACITY }]}>
        {career} · {idLabel}
      </Text>
    </LinearGradient>
  );
}
