import type { ReactNode } from 'react';
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Button, Icon, type IconName } from '@shared/ui/atoms';
import { PermissionIllustration, type PermissionKind } from '@shared/ui/organisms';
import { DetailTemplate } from '@shared/ui/templates';

type Props = {
  permission: Exclude<PermissionKind, 'notifications'>;
  title: string;
  description: string;
  alternativeTitle: string;
  children: ReactNode;
  actionLabel: string;
  actionIcon: IconName;
  onContinue: () => void;
  continueDisabled?: boolean;
  settingsLabel?: string;
  onSettings?: () => void;
};

// Estructura compartida por las tres contingencias del Figma.
export function PermissionFallbackScreen({
  permission, title, description, alternativeTitle, children,
  actionLabel, actionIcon, onContinue, continueDisabled,
  settingsLabel = 'Activar en Ajustes', onSettings,
}: Props) {
  const { colors, typography, radius, elevation } = useTheme();

  return (
    <DetailTemplate
      topBar={null}
      content={(
        <View style={{ gap: 14 }}>
          <View style={{ alignItems: 'center' }}>
            <PermissionIllustration permission={permission} state="denied" size={132} />
          </View>
          <View style={{ gap: spacing.sm }}>
            <Text accessibilityRole="header" style={[typography.titleLarge, { color: colors.text.primary, textAlign: 'center' }]}>
              {title}
            </Text>
            <Text style={[typography.bodyMedium, { color: colors.text.muted, textAlign: 'center' }]}>
              {description}
            </Text>
          </View>
          <View style={{
            backgroundColor: colors.bg.surface,
            borderRadius: radius.xl,
            padding: spacing.lg,
            gap: 10,
            ...elevation.elevation1,
          }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
              <Icon name="sparkles" size={14} color={colors.brand.primary} />
              <Text style={[typography.labelSmall, { color: colors.brand.primary }]}>{alternativeTitle}</Text>
            </View>
            {children}
          </View>
        </View>
      )}
      action={(
        <View style={{ gap: spacing.sm }}>
          <Button label={actionLabel} icon={actionIcon} onPress={onContinue} disabled={continueDisabled} />
          {onSettings && (
            <Button label={settingsLabel} variant="secondary" icon="settings" onPress={onSettings} />
          )}
        </View>
      )}
    />
  );
}
