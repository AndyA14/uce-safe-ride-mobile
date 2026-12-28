// Leyenda de las zonas de riesgo sobre el mapa: un punto de color y una etiqueta por nivel.
import { Text, View } from 'react-native';

import { useTheme } from '@shared/theme';
import { RISK_COLORS } from '@shared/ui/organisms';

import { RISK_LEGEND, RISK_LEGEND_ACCESSIBILITY_LABEL } from './riskZoneTexts';

// Medidas del Figma. No hay tokens para ellas.
const LEGEND_WIDTH = 196;
const LEGEND_HEIGHT = 32;
const LEGEND_RADIUS = 18;
// Las medidas recibidas no dan el color de la sombra (0, 4, desenfoque 12): se usa el de elevation2.
const LEGEND_SHADOW = [{ offsetX: 0, offsetY: 4, blurRadius: 12, spreadDistance: 0, color: '#0033A01A' }];
// Tampoco dan el punto ni su separación: se usan los de Badge. Los 3 niveles se reparten el ancho.
const DOT_SIZE = 8;
const DOT_GAP = 6;
// No está en el Figma: tope con letra grande del sistema, para que los 3 niveles quepan en 196 × 32.
const MAX_FONT_MULTIPLIER = 1.3;

export function RiskLegend() {
  const { colors, typography, radius } = useTheme();

  return (
    <View
      accessible
      accessibilityLabel={RISK_LEGEND_ACCESSIBILITY_LABEL}
      style={{
        width: LEGEND_WIDTH,
        height: LEGEND_HEIGHT,
        borderRadius: LEGEND_RADIUS,
        backgroundColor: colors.bg.surface,
        boxShadow: LEGEND_SHADOW,
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-evenly',
      }}
    >
      {RISK_LEGEND.map(({ level, label }) => (
        <View key={level} style={{ flexDirection: 'row', alignItems: 'center', gap: DOT_GAP }}>
          <View
            style={{ width: DOT_SIZE, height: DOT_SIZE, borderRadius: radius.full, backgroundColor: RISK_COLORS[level] }}
          />
          <Text
            maxFontSizeMultiplier={MAX_FONT_MULTIPLIER}
            style={[typography.labelSmall, { color: colors.text.primary }]}
          >
            {label}
          </Text>
        </View>
      ))}
    </View>
  );
}
