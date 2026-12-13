/**
 * Notificaciones push con Expo.
 *
 * Flujo: pedir permiso → obtener el token de Expo del teléfono → registrarlo en el backend
 * (POST /notifications/me/devices). El backend usa ese token para enviar los avisos.
 * Al cerrar sesión se da de baja el teléfono para que no le lleguen avisos de otra cuenta.
 *
 * Importante: las push remotas no funcionan en Expo Go (Android, desde el SDK 53) ni en
 * emuladores. Hay que probarlas en un teléfono real con una build de desarrollo (ver README).
 */
import Constants from 'expo-constants';
import * as Device from 'expo-device';
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';

import type { DevicePlatform, PushDevice } from '@/types/api';

import { api } from './api';
import { loadPushDeviceId, savePushDeviceId } from './session-storage';

/** Canal de Android donde se publican los avisos (Android 8+ exige uno). */
export const ANDROID_CHANNEL_ID = 'avisos';

/** Motivos por los que no se pudo obtener el token (se muestran o se registran en consola). */
export type PushUnavailableReason = 'not-a-device' | 'permission-denied' | 'missing-project-id' | 'error';

/** Resultado de pedir el token: el token o el motivo por el que no hay. */
export type PushTokenResult = { ok: true; token: string } | { ok: false; reason: PushUnavailableReason };

/**
 * Define cómo se muestra un aviso que llega con la app abierta: banner, lista de
 * notificaciones y sonido. Se llama una sola vez al cargar la app.
 */
export function configureForegroundNotifications(): void {
  Notifications.setNotificationHandler({
    handleNotification: async () => ({
      shouldShowBanner: true,
      shouldShowList: true,
      shouldPlaySound: true,
      shouldSetBadge: false,
    }),
  });
}

/** Lee el projectId de EAS (lo exige Expo para generar el token). Lo escribe `eas init` en app.json. */
function easProjectId(): string | undefined {
  return Constants.expoConfig?.extra?.eas?.projectId ?? Constants.easConfig?.projectId;
}

/**
 * Pide permiso al usuario y devuelve el token de Expo del teléfono.
 *
 * @param devicePushToken Token nativo (FCM/APNs) ya conocido. Se pasa cuando el sistema avisa
 *   que cambió: así Expo no vuelve a pedir el token nativo, lo que dispararía el mismo aviso
 *   otra vez y provocaría un ciclo infinito.
 */
export async function getExpoPushToken(devicePushToken?: Notifications.DevicePushToken): Promise<PushTokenResult> {
  // En Android 13+ el canal debe existir antes de pedir el token o el permiso no se muestra.
  if (Platform.OS === 'android') {
    await Notifications.setNotificationChannelAsync(ANDROID_CHANNEL_ID, {
      name: 'Avisos de viajes',
      importance: Notifications.AndroidImportance.HIGH,
      vibrationPattern: [0, 250, 250, 250],
    });
  }

  // Los emuladores y simuladores no reciben push remotas.
  if (!Device.isDevice) return { ok: false, reason: 'not-a-device' };

  // Pide el permiso solo si todavía no se concedió (el sistema no lo vuelve a mostrar si se negó).
  const current = await Notifications.getPermissionsAsync();
  const permission = current.granted ? current : await Notifications.requestPermissionsAsync();
  if (!permission.granted) return { ok: false, reason: 'permission-denied' };

  const projectId = easProjectId();
  if (!projectId) return { ok: false, reason: 'missing-project-id' };

  try {
    const { data } = await Notifications.getExpoPushTokenAsync({ projectId, devicePushToken });
    return { ok: true, token: data };
  } catch (error) {
    console.warn('No se pudo obtener el token de Expo', error);
    return { ok: false, reason: 'error' };
  }
}

/** Registra el token en el backend y guarda el id del teléfono para darlo de baja después. */
export async function registerDevice(token: string): Promise<PushDevice> {
  const device = await api.post<PushDevice>('/notifications/me/devices', {
    token,
    platform: Platform.OS as DevicePlatform,
  });
  await savePushDeviceId(device.id);
  return device;
}

/**
 * Pide el token y lo registra. Devuelve el motivo si no se pudo, sin lanzar errores:
 * la app funciona igual sin push (los avisos siguen en la bandeja).
 *
 * @param devicePushToken Token nativo recién renovado (ver getExpoPushToken).
 */
export async function enablePushNotifications(
  devicePushToken?: Notifications.DevicePushToken,
): Promise<PushTokenResult> {
  const result = await getExpoPushToken(devicePushToken);
  if (!result.ok) return result;
  try {
    await registerDevice(result.token);
    return result;
  } catch (error) {
    console.warn('No se pudo registrar el teléfono en el backend', error);
    return { ok: false, reason: 'error' };
  }
}

/** Da de baja el teléfono en el backend (al cerrar sesión). Ignora errores: la sesión se cierra igual. */
export async function unregisterDevice(): Promise<void> {
  const deviceId = await loadPushDeviceId();
  if (!deviceId) return;
  try {
    await api.delete(`/notifications/me/devices/${deviceId}`);
  } catch (error) {
    console.warn('No se pudo dar de baja el teléfono', error);
  }
}

/** Ignora las respuestas de botones de acción; solo cuenta tocar la notificación. */
export function isDefaultTap(response: Notifications.NotificationResponse): boolean {
  return response.actionIdentifier === Notifications.DEFAULT_ACTION_IDENTIFIER;
}
