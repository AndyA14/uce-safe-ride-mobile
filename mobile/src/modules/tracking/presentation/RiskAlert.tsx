// Aviso de que la ruta cruza una zona de riesgo alto, arriba del panel de llegada.
// No usa AlertCard: el Figma lo dibuja con otro radio, borde, colores y con Kuntur en vez de un ícono.
import { Text, View } from 'react-native';

import { spacing, useTheme, type ColorTokens, type ThemeMode } from '@shared/theme';
import { KunturAvatar } from '@shared/ui/atoms';
import { RISK_COLORS } from '@shared/ui/organisms';

import { RISK_ALERT_DETAIL, RISK_ALERT_TITLE } from './riskZoneTexts';

// Medidas del Figma. Las que coinciden con un token lo usan.
// Alto mínimo y no fijo: con letra grande, o en pantallas de menos de 360, el texto ocupa más líneas.
const ALERT_MIN_HEIGHT = 97;
const ALERT_RADIUS = 18; // no hay token para 18
const ALERT_BORDER_WIDTH = 1.5;
const AVATAR_SIZE = 40;
// Desde el borde exterior: el avatar a 16 y el texto a 68 (16 + 40 + 12), de 262 de ancho en 345 (quedan 15).
const ALERT_PADDING_LEFT = spacing.lg - ALERT_BORDER_WIDTH;
const ALERT_PADDING_RIGHT = 15 - ALERT_BORDER_WIDTH;
const ALERT_GAP = spacing.md; // 12
// Las medidas recibidas no dan estas dos: la separación entre textos es la de AlertCard, y el margen vertical
// solo cuenta cuando el texto pasa de 4 líneas.
const TEXTS_GAP = spacing.xs; // 4
const ALERT_PADDING_VERTICAL = spacing.sm; // 8

type AlertColors = { background: string; border: string; title: string; detail: string };

// En claro, los colores del Figma. No tienen token: status.dangerSoft es #FEF2F2 y dangerStrong #991B1B.
// El borde es el mismo rojo de las zonas altas.
const LIGHT_COLORS: AlertColors = {
  background: '#FEE2E2',
  border: RISK_COLORS.HIGH,
  title: '#801414',
  detail: '#732121',
};

// El Figma no define el modo oscuro: se usan los tokens de peligro del tema.
function getAlertColors(mode: ThemeMode, colors: ColorTokens): AlertColors {
  if (mode === 'light') return LIGHT_COLORS;
  return {
    background: colors.status.dangerSoft,
    border: colors.status.danger,
    title: colors.status.dangerStrong,
    detail: colors.status.dangerStrong,
  };
}

export function RiskAlert() {
  const { mode, colors, typography } = useTheme();
  const alertColors = getAlertColors(mode, colors);

  return (
    // accessible agrupa el aviso para que el lector de pantalla lea los dos textos juntos (igual que AlertCard).
    <View
      accessible
      accessibilityRole="alert"
      style={{
        flexDirection: 'row',
        alignItems: 'center',
        gap: ALERT_GAP,
        minHeight: ALERT_MIN_HEIGHT,
        paddingVertical: ALERT_PADDING_VERTICAL,
        paddingLeft: ALERT_PADDING_LEFT,
        paddingRight: ALERT_PADDING_RIGHT,
        borderRadius: ALERT_RADIUS,
        borderWidth: ALERT_BORDER_WIDTH,
        borderColor: alertColors.border,
        backgroundColor: alertColors.background,
      }}
    >
      <KunturAvatar state="alerta" size={AVATAR_SIZE} />
      <View style={{ flex: 1, gap: TEXTS_GAP }}>
        <Text style={[typography.labelMedium, { color: alertColors.title }]}>{RISK_ALERT_TITLE}</Text>
        <Text style={[typography.caption, { color: alertColors.detail }]}>{RISK_ALERT_DETAIL}</Text>
      </View>
    </View>
  );
}
