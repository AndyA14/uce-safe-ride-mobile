/**
 * Conecta las notificaciones push con la sesión:
 * - Al iniciar sesión (o abrir la app con sesión) registra el teléfono.
 * - Si Expo cambia el token, lo vuelve a registrar.
 * - Al tocar una notificación abre la bandeja de avisos.
 */
import * as Notifications from 'expo-notifications';
import { useRouter } from 'expo-router';
import { useEffect } from 'react';

import { enablePushNotifications, isDefaultTap } from '@/services/push';
import { useSession } from '@/store/session';

export function usePushNotifications(): void {
  const { status } = useSession();
  const router = useRouter();
  const signedIn = status === 'signedIn';
  // Última notificación tocada: cubre el caso en que la app estaba cerrada y se abrió al tocarla.
  const lastResponse = Notifications.useLastNotificationResponse();

  // Registro del teléfono y escucha de cambios de token, solo con sesión iniciada.
  useEffect(() => {
    if (!signedIn) return;
    void enablePushNotifications().then((result) => {
      if (!result.ok) console.info('Notificaciones push no disponibles:', result.reason);
    });
    // Si el sistema renueva el token nativo (FCM/APNs), el de Expo también cambia: se calcula
    // el nuevo a partir del token nativo recibido y se registra para no perder avisos.
    const subscription = Notifications.addPushTokenListener((devicePushToken) => {
      void enablePushNotifications(devicePushToken);
    });
    return () => subscription.remove();
  }, [signedIn]);

  // Abre la bandeja al tocar una notificación (con la app abierta, en segundo plano o cerrada).
  useEffect(() => {
    if (!signedIn || !lastResponse || !isDefaultTap(lastResponse)) return;
    router.push('/notifications');
    // Se limpia para no volver a abrir la bandeja la próxima vez que cambie la sesión.
    void Notifications.clearLastNotificationResponseAsync();
  }, [signedIn, lastResponse, router]);
}
