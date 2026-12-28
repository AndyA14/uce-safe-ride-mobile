import { useEffect, useState } from 'react';
import { AppState, Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Button, type BadgeProps } from '@shared/ui/atoms';
import { AlertCard, ListItem } from '@shared/ui/molecules';
import { TopBar } from '@shared/ui/organisms';
import { DetailTemplate } from '@shared/ui/templates';

import type { DevicePermission } from './devicePermissions';
import { countPermissionWarnings, readPermissionOverview, type OverviewStatus, type PermissionOverview } from './permissionOverview';

const BADGES: Record<OverviewStatus, BadgeProps> = {
  granted: { label: 'Activo', tone: 'success' },
  provisional: { label: 'Provisional', tone: 'info' },
  denied: { label: 'Denegado', tone: 'warning' },
  blocked: { label: 'Bloqueado', tone: 'warning' },
  undetermined: { label: 'Sin solicitar', tone: 'neutral' },
  'service-off': { label: 'GPS apagado', tone: 'warning' },
  unavailable: { label: 'Sin datos', tone: 'neutral' },
  loading: { label: 'Consultando', tone: 'neutral' },
};

type Props = {
  onBack: () => void;
  onSelect: (permission: DevicePermission) => void;
  onSettings: () => void;
};

export function PermissionSettingsScreen({ onBack, onSelect, onSettings }: Props) {
  const { colors, typography } = useTheme();
  const [overview, setOverview] = useState<PermissionOverview>({
    location: 'loading', camera: 'loading', notifications: 'loading',
  });

  useEffect(() => {
    let generation = 0;
    let mounted = true;
    function refresh() {
      const request = ++generation;
      void readPermissionOverview().then((result) => {
        if (mounted && generation === request) setOverview(result);
      });
    }
    refresh();
    const subscription = AppState.addEventListener('change', (state) => {
      if (state === 'active') refresh();
    });
    return () => {
      mounted = false;
      subscription.remove();
    };
  }, []);

  const warnings = countPermissionWarnings(overview);

  return (
    <DetailTemplate
      topBar={<TopBar variant="back" title="Permisos de la app" onBackPress={onBack} />}
      content={(
        <View style={{ gap: spacing.md }}>
          <Text style={[typography.bodyMedium, { color: colors.text.muted }]}>
            Administra los permisos que Kuntur utiliza para acompañarte durante el viaje.
          </Text>
          {warnings > 0 && (
            <AlertCard tone="warning" title={warnings === 1 ? '1 permiso por revisar' : `${warnings} permisos por revisar`}
              description="Puedes seguir usando la aplicación con funciones limitadas." />
          )}
          <ListItem icon="map-pin" title="Ubicación" description="Paradas cercanas" badge={BADGES[overview.location]}
            showChevron onPress={() => onSelect('location')} />
          <ListItem icon="camera" title="Cámara" description="Escaneo de QR" badge={BADGES[overview.camera]}
            showChevron onPress={() => onSelect('camera')} />
          <ListItem icon="phone" title="Teléfono" description="Marcador del sistema, sin permiso adicional"
            badge={{ label: 'No requerido', tone: 'neutral' }} />
          <ListItem icon="bell" title="Avisos" description="Notificaciones" badge={BADGES[overview.notifications]}
            showChevron onPress={() => onSelect('notifications')} />
        </View>
      )}
      action={<Button label="Abrir ajustes del dispositivo" icon="settings" onPress={onSettings} />}
    />
  );
}
