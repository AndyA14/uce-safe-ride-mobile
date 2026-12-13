/** Molécula de un aviso de la bandeja: título, texto, fecha y marca de "Nuevo" si no se leyó. */
import { Pressable, StyleSheet, View } from 'react-native';

import type { AppNotification } from '@/types/api';
import { useTheme } from '@/theme';

import { AppText } from './AppText';

/** Formato corto de fecha y hora en la zona del teléfono, por ejemplo "13 dic, 18:30". */
const dateFormat = new Intl.DateTimeFormat('es-EC', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

/** Propiedades del aviso. */
interface NotificationItemProps {
  notification: AppNotification;
  /** Acción al tocarlo (marcarlo como leído). */
  onPress: (notification: AppNotification) => void;
}

export function NotificationItem({ notification, onPress }: NotificationItemProps) {
  const theme = useTheme();
  const unread = notification.read_at === null;
  const when = dateFormat.format(new Date(notification.created_at));

  return (
    <Pressable
      onPress={() => onPress(notification)}
      accessibilityRole="button"
      // El lector de pantalla anuncia si es nuevo, el título, el texto y la fecha.
      accessibilityLabel={`${unread ? 'Nuevo. ' : ''}${notification.title}. ${notification.body}. ${when}`}
      style={({ pressed }) => [
        styles.row,
        {
          minHeight: theme.touchTarget,
          padding: theme.space.lg,
          gap: theme.space.xs,
          borderRadius: theme.radius.lg,
          backgroundColor: pressed ? theme.colors.bg.subtle : theme.colors.bg.elevated,
          borderColor: unread ? theme.colors.brand.primary : theme.colors.border.default,
        },
      ]}
    >
      <View style={[styles.header, { gap: theme.space.sm }]}>
        <AppText variant="Label/Medium" style={styles.title}>
          {notification.title}
        </AppText>
        {/* "Nuevo" en texto: el estado no se indica solo con color. */}
        {unread ? (
          <AppText variant="Caption" style={{ color: theme.colors.brand.primary }}>
            Nuevo
          </AppText>
        ) : null}
      </View>
      <AppText variant="Body/Small" tone="secondary">
        {notification.body}
      </AppText>
      <AppText variant="Caption" tone="secondary">
        {when}
      </AppText>
    </Pressable>
  );
}

// Tarjeta con borde; el título ocupa el espacio libre y "Nuevo" queda a la derecha.
const styles = StyleSheet.create({
  row: { borderWidth: 1 },
  header: { flexDirection: 'row', alignItems: 'center' },
  title: { flex: 1 },
});
