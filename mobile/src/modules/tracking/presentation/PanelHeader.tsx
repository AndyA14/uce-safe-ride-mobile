// Fila superior de los paneles de Mapa en vivo: ruta, título y "En vivo".
// Es lo único que se ve en la altura mínima del panel (sheetPeek de MapPanelTemplate).
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Badge, RouteBadge } from '@shared/ui/atoms';

import type { LiveRoute } from '../domain/liveTrip';

// Las medidas recibidas no dan esta separación: se usa la de TripCard.
const HEADER_GAP = spacing.sm; // 8
// Desviaciones del Figma, que solo define 393 de ancho y letra normal, para que el título no se corte:
// - Si no cabe, el título se reduce lo justo: en 360, "Recorrido · 5 paradas" pasa de 17 a unos 16.
//   El mínimo es la mitad; en 320 de ancho y con letra grande necesita el 55 %.
//   Solo lo aplica iOS: Android (React Native 0.88) ignora minimumFontScale y reduce hasta que quepa.
const TITLE_MIN_SCALE = 0.5;
// - Con letra grande del sistema el título crece hasta 1,3 (así la fila cabe en la altura mínima del panel)
//   y las insignias no crecen: el ancho que ganarían se lo quitarían al título.
const TITLE_MAX_FONT_MULTIPLIER = 1.3;
const BADGE_MAX_FONT_MULTIPLIER = 1;

export function PanelHeader({ route, title }: { route: LiveRoute; title: string }) {
  const { colors, typography } = useTheme();

  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: HEADER_GAP }}>
      <RouteBadge line={route.line} label={route.label} maxFontSizeMultiplier={BADGE_MAX_FONT_MULTIPLIER} />
      <Text
        numberOfLines={1}
        adjustsFontSizeToFit
        minimumFontScale={TITLE_MIN_SCALE}
        maxFontSizeMultiplier={TITLE_MAX_FONT_MULTIPLIER}
        style={[typography.titleMedium, { flex: 1, color: colors.text.primary }]}
      >
        {title}
      </Text>
      <Badge label="En vivo" tone="success" maxFontSizeMultiplier={BADGE_MAX_FONT_MULTIPLIER} />
    </View>
  );
}
