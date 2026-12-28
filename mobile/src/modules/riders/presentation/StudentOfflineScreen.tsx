import type { ReactNode } from 'react';
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';
import { AlertCard } from '@shared/ui/molecules';
import { ScreenState } from '@shared/ui/organisms';
import { DashboardTemplate } from '@shared/ui/templates';

type Props = {
  bottomNav: ReactNode;
  onRetry: () => void;
};

export function StudentOfflineScreen({ bottomNav, onRetry }: Props) {
  const { colors, typography } = useTheme();

  return (
    <DashboardTemplate
      topBar={(
        <View style={{ paddingHorizontal: spacing.xl, gap: spacing.xs }}>
          <Text style={[typography.overline, { color: colors.text.muted }]}>Rutas UCE</Text>
          <Text accessibilityRole="header" style={[typography.titleLarge, { color: colors.text.primary }]}>
            Rutas guardadas
          </Text>
        </View>
      )}
      hero={<ScreenState state="offline" title="Sin conexión"
        message="No podemos actualizar la ubicación del bus. Revisa tu conexión e inténtalo nuevamente."
        actionLabel="Reintentar" onActionPress={onRetry} />}
      mainCard={(
        <View style={{ gap: spacing.sm }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: spacing.sm }}>
            <Icon name="clock" size={16} color={colors.text.muted} />
            <Text style={[typography.caption, { color: colors.text.muted }]}>Sin horarios guardados</Text>
          </View>
          <AlertCard tone="info" icon="download" title="No hay información guardada"
            description="Cuando haya conexión, podrás consultar las rutas disponibles." />
        </View>
      )}
      bottomNav={bottomNav}
    />
  );
}
