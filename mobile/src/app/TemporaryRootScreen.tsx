// TEMPORAL (USR-87): pantalla de prueba solo para verificar la raíz en el teléfono
// (área segura, fuentes, tema claro/oscuro y barra de estado). Se reemplaza al agregar la navegación.
import { Text, View } from 'react-native';

import { brand } from '@shared/config/brand';
import { spacing, useTheme } from '@shared/theme';
import { Logo } from '@shared/ui/atoms';
import { AlertCard } from '@shared/ui/molecules';
import { Screen } from '@shared/ui/templates';

export function TemporaryRootScreen() {
  const { colors, typography } = useTheme();

  return (
    <Screen>
      {/* Screen no pone margen lateral: los 24 de las plantillas. */}
      <View style={{ paddingHorizontal: spacing.xl, gap: spacing.lg }}>
        <Logo />
        <Text style={[typography.displayLarge, { color: colors.text.primary }]}>{brand.appName}</Text>
        <Text style={[typography.bodyMedium, { color: colors.text.muted }]}>
          Movilidad segura para la comunidad UCE
        </Text>
        <AlertCard tone="info" title="Pantalla temporal" description="Verificación de la raíz de la app (USR-87)." />
      </View>
    </Screen>
  );
}
