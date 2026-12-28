import { StackActions, useNavigation, type NavigationProp, type ParamListBase } from '@react-navigation/native';
import { useEffect, useRef, useState } from 'react';
import { AppState, Text, View } from 'react-native';

import {
  getDevicePermission,
  isLocationServiceEnabled,
  openPermissionSettings,
  requestDevicePermission,
  type DevicePermission,
} from '@shared/permissions/devicePermissions';
import { PermissionRequestScreen } from '@shared/permissions/PermissionRequestScreen';
import { spacing, useTheme } from '@shared/theme';
import { useToast } from '@shared/toast';
import { Button } from '@shared/ui/atoms';
import { PermissionIllustration, type PermissionKind } from '@shared/ui/organisms';
import { DetailTemplate } from '@shared/ui/templates';

import { getPermissionDestination } from './permissionFlow';
import { getTabRoute, ROLE_TABS_SCREEN } from './roleTabs';

export const STUDENT_PERMISSION_ROUTE = 'StudentPermissions';

type Destination = ReturnType<typeof getPermissionDestination>;
type Decision = Parameters<typeof getPermissionDestination>[1];

async function isUsable(permission: DevicePermission, request: boolean): Promise<boolean> {
  const status = request
    ? await requestDevicePermission(permission)
    : await getDevicePermission(permission);

  if (status !== 'granted' && status !== 'provisional') return false;
  return permission !== 'location' || await isLocationServiceEnabled();
}

// Entrada temporal de desarrollo hasta integrar el acceso real de USR-52.
export function StudentPermissionFlow() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const toast = useToast();
  const { colors, typography } = useTheme();
  const [destination, setDestination] = useState<Destination>({
    kind: 'request',
    permission: 'location',
  });
  const busy = useRef(false);
  const [pending, setPending] = useState(false);
  const checkingSettings = useRef<DevicePermission | null>(null);

  function advance(permission: PermissionKind, decision: Decision) {
    if (!navigation.isFocused()) return;
    const next = getPermissionDestination(permission, decision);
    if (next.kind === 'finish') {
      navigation.dispatch(StackActions.popTo(ROLE_TABS_SCREEN.student, { screen: getTabRoute('student', 1) }));
    } else {
      setDestination(next);
    }
  }

  useEffect(() => {
    // Solo se consulta al regresar de Ajustes, nunca se vuelve a pedir automáticamente.
    const subscription = AppState.addEventListener('change', (state) => {
      if (state !== 'active' || !checkingSettings.current) return;
      const permission = checkingSettings.current;
      checkingSettings.current = null;
      void isUsable(permission, false).then((usable) => {
        if (!usable || !navigation.isFocused()) return;
        setDestination((current) =>
          current.kind === 'fallback' && current.permission === permission
            ? getPermissionDestination(permission, 'continue')
            : current,
        );
      }).catch(() => {
        if (navigation.isFocused()) toast.show({ icon: 'triangle-alert', message: 'No pudimos consultar el permiso.' });
      });
    });
    return () => subscription.remove();
  }, [navigation, toast]);

  async function allow(permission: PermissionKind) {
    if (busy.current) return;
    // Abrir el marcador no requiere permiso de llamadas ni realiza una llamada.
    if (permission === 'phone') {
      advance(permission, 'continue');
      return;
    }

    busy.current = true;
    setPending(true);
    try {
      const usable = await isUsable(permission, true);
      advance(permission, usable ? 'continue' : 'denied');
    } catch {
      if (navigation.isFocused()) {
        toast.show({ icon: 'triangle-alert', message: 'No pudimos solicitar el permiso. Puedes reintentar u omitirlo.' });
      }
    } finally {
      busy.current = false;
      setPending(false);
    }
  }

  async function settings(permission: DevicePermission) {
    checkingSettings.current = permission;
    try {
      await openPermissionSettings();
    } catch {
      checkingSettings.current = null;
      if (navigation.isFocused()) toast.show({ icon: 'triangle-alert', message: 'No pudimos abrir Ajustes.' });
    }
  }

  if (destination.kind === 'finish') return null;
  const { permission } = destination;

  if (destination.kind === 'request') {
    return (
      <PermissionRequestScreen
        permission={permission}
        onAllow={() => { void allow(permission); }}
        onSkip={() => { if (!busy.current) advance(permission, 'skipped'); }}
        pending={pending}
      />
    );
  }

  // Contingencia temporal: se sustituye por las tres pantallas del Figma en los siguientes cambios.
  return (
    <DetailTemplate
      topBar={null}
      content={(
        <View style={{ alignItems: 'center', gap: spacing.lg }}>
          <PermissionIllustration permission={permission} state="denied" size={132} />
          <Text style={[typography.titleLarge, { color: colors.text.primary, textAlign: 'center' }]}>
            Puedes continuar sin este permiso
          </Text>
        </View>
      )}
      action={(
        <View style={{ gap: spacing.sm }}>
          <Button label="Continuar" onPress={() => advance(permission, 'continue')} />
          {permission !== 'phone' && (
            <Button label="Abrir Ajustes" variant="secondary" icon="settings"
              onPress={() => { void settings(permission); }} />
          )}
        </View>
      )}
    />
  );
}
