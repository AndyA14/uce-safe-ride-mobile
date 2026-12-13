/** Bandeja de avisos: lista con "deslizar para actualizar" y opción de marcar todo como leído. */
import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { FlatList, RefreshControl, View } from 'react-native';

import { AppText } from '@/components/AppText';
import { Button } from '@/components/Button';
import { NotificationItem } from '@/components/NotificationItem';
import { markAllRead, fetchInbox, markRead } from '@/services/notifications';
import type { AppNotification, Inbox } from '@/types/api';
import { useTheme } from '@/theme';

export default function NotificationsScreen() {
  const theme = useTheme();
  // Avisos cargados (null mientras llega la primera respuesta).
  const [inbox, setInbox] = useState<Inbox | null>(null);
  // true mientras el usuario desliza para actualizar.
  const [refreshing, setRefreshing] = useState(false);
  // Error de carga para mostrarlo en lugar de la lista.
  const [error, setError] = useState<string | null>(null);

  /** Pide la bandeja al backend. */
  const load = useCallback(async () => {
    try {
      setInbox(await fetchInbox());
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }, []);

  // Recarga cada vez que se entra a la pantalla (por ejemplo, al tocar una notificación push).
  useFocusEffect(
    useCallback(() => {
      void load();
    }, [load]),
  );

  /** Gesto de deslizar hacia abajo. */
  async function handleRefresh() {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }

  /** Al tocar un aviso no leído se marca como leído y se actualiza la lista sin recargar todo. */
  async function handlePress(notification: AppNotification) {
    if (notification.read_at !== null) return;
    try {
      const updated = await markRead(notification.id);
      setInbox((current) =>
        current && {
          unread: Math.max(0, current.unread - 1),
          items: current.items.map((n) => (n.id === updated.id ? updated : n)),
        },
      );
    } catch (e) {
      setError((e as Error).message);
    }
  }

  /** Marca todos como leídos y recarga. */
  async function handleReadAll() {
    await markAllRead().catch((e: Error) => setError(e.message));
    await load();
  }

  return (
    <FlatList
      data={inbox?.items ?? []}
      keyExtractor={(n) => n.id}
      renderItem={({ item }) => <NotificationItem notification={item} onPress={handlePress} />}
      contentContainerStyle={{ padding: theme.space.lg, gap: theme.space.md }}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={handleRefresh} tintColor={theme.colors.brand.primary} />}
      ListHeaderComponent={
        inbox && inbox.unread > 0 ? (
          <View style={{ gap: theme.space.sm }}>
            <AppText tone="secondary">{inbox.unread === 1 ? '1 aviso sin leer' : `${inbox.unread} avisos sin leer`}</AppText>
            <Button label="Marcar todo como leído" variant="secondary" onPress={handleReadAll} />
          </View>
        ) : undefined
      }
      ListEmptyComponent={
        <AppText tone={error ? 'danger' : 'secondary'} accessibilityLiveRegion="polite">
          {error ?? (inbox ? 'No tienes avisos todavía.' : 'Cargando avisos…')}
        </AppText>
      }
    />
  );
}
