import { StackActions, useNavigation, useRoute, type NavigationProp, type ParamListBase } from '@react-navigation/native';
import { useCallback, useEffect, useRef, useState } from 'react';
import { BackHandler } from 'react-native';

import {
  getDevicePermission,
  isLocationServiceEnabled,
  openPermissionSettings,
  requestDevicePermission,
  type DevicePermission,
} from '@shared/permissions/devicePermissions';
import { PermissionRequestScreen } from '@shared/permissions/PermissionRequestScreen';
import { LocationFallbackScreen, type ManualStopOption } from '@shared/permissions/LocationFallbackScreen';
import { CameraFallbackScreen } from '@shared/permissions/CameraFallbackScreen';
import { PhoneFallbackScreen } from '@shared/permissions/PhoneFallbackScreen';
import { PermissionSettingsScreen } from '@shared/permissions/PermissionSettingsScreen';
import { useToast } from '@shared/toast';
import { type PermissionKind } from '@shared/ui/organisms';

import { getPermissionDestination } from './permissionFlow';
import { getTabRoute, ROLE_TABS_SCREEN } from './roleTabs';
import { studentLiveTripSource } from './studentLiveTripSource';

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
  const route = useRoute();
  const initialPanel = (route.params as { initialPanel?: boolean } | undefined)?.initialPanel === true;
  const [showPanel, setShowPanel] = useState(initialPanel);
  const [panelPermission, setPanelPermission] = useState<DevicePermission | null>(null);
  const [destination, setDestination] = useState<Destination>({
    kind: 'request',
    permission: 'location',
  });
  const busy = useRef(false);
  const [pending, setPending] = useState(false);
  const [manualStops, setManualStops] = useState<ManualStopOption[]>([]);
  const [selectedStop, setSelectedStop] = useState<ManualStopOption>();
  const showLocationFallback = destination.kind === 'fallback' && destination.permission === 'location';

  useEffect(() => {
    if (!showLocationFallback) return;
    // Datos de ejemplo del mapa compartido. Las paradas reales se conectarán en las tareas de datos.
    return studentLiveTripSource.watch((trip) => {
      setManualStops(trip.stops
        .filter((stop) => stop.id === 'stop-3' || stop.id === 'stop-4')
        .map((stop) => ({
          id: stop.id,
          name: stop.name,
          description: `Ruta ${trip.route.line} · ${stop.time} (ejemplo)`,
        })));
    });
  }, [showLocationFallback]);

  function advance(permission: PermissionKind, decision: Decision) {
    if (!navigation.isFocused()) return;
    const next = getPermissionDestination(permission, decision);
    if (next.kind === 'finish') {
      if (selectedStop) toast.show({ icon: 'map-pin', message: `Parada de ejemplo elegida: ${selectedStop.name}` });
      navigation.dispatch(StackActions.popTo(ROLE_TABS_SCREEN.student, { screen: getTabRoute('student', 1) }));
    } else {
      setDestination(next);
    }
  }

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

  async function settings() {
    try {
      await openPermissionSettings();
    } catch {
      if (navigation.isFocused()) toast.show({ icon: 'triangle-alert', message: 'No pudimos abrir Ajustes.' });
    }
  }

  const closePanel = useCallback(() => {
    if (busy.current) return;
    if (initialPanel) {
      navigation.goBack();
      return;
    }
    setShowPanel(false);
    if (destination.kind === 'fallback' && destination.permission !== 'phone') {
      const permission = destination.permission;
      void isUsable(permission, false).then((usable) => {
        if (usable && navigation.isFocused()) {
          setDestination((current) => current.kind === 'fallback' && current.permission === permission
            ? getPermissionDestination(permission, 'continue') : current);
        }
      }).catch(() => {
        if (navigation.isFocused()) toast.show({ icon: 'triangle-alert', message: 'No pudimos consultar el permiso.' });
      });
    }
  }, [destination, initialPanel, navigation, toast]);

  useEffect(() => {
    const subscription = BackHandler.addEventListener('hardwareBackPress', () => {
      if (!showPanel || !navigation.isFocused()) return false;
      if (busy.current) return true;
      if (panelPermission) {
        setPanelPermission(null);
        return true;
      }
      // El botón Atrás del panel tiene el mismo resultado que el del sistema.
      closePanel();
      return true;
    });
    return () => subscription.remove();
  }, [closePanel, navigation, panelPermission, showPanel]);

  if (showPanel && panelPermission) {
    return (
      <PermissionRequestScreen
        permission={panelPermission}
        pending={pending}
        onAllow={() => {
          if (busy.current) return;
          busy.current = true;
          setPending(true);
          void requestDevicePermission(panelPermission).then(() => {
            setPanelPermission(null);
          }).catch(() => {
            toast.show({ icon: 'triangle-alert', message: 'No pudimos solicitar el permiso.' });
          }).finally(() => {
            busy.current = false;
            setPending(false);
          });
        }}
        onSkip={() => { if (!busy.current) setPanelPermission(null); }}
      />
    );
  }

  if (showPanel) {
    return <PermissionSettingsScreen onBack={closePanel} onSelect={setPanelPermission}
      onSettings={() => { void settings(); }} />;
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

  if (permission === 'location') {
    return (
      <LocationFallbackScreen
        stops={manualStops}
        onSelectStop={(stop) => {
          setSelectedStop(stop);
          advance('location', 'continue');
        }}
        onContinueWithoutStop={() => advance('location', 'continue')}
        onSettings={() => setShowPanel(true)}
      />
    );
  }

  if (permission === 'camera') {
    return (
      <CameraFallbackScreen
        onContinue={(hasValidFormat) => {
          if (hasValidFormat) {
            toast.show({ icon: 'check', message: 'Formato correcto. El abordaje aún no se ha validado.' });
          }
          advance('camera', 'continue');
        }}
        onSettings={() => setShowPanel(true)}
      />
    );
  }

  return <PhoneFallbackScreen onContinue={() => advance('phone', 'continue')} onSettings={() => setShowPanel(true)} />;
}
