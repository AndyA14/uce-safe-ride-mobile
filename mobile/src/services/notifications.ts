/** Llamadas a la bandeja de avisos del backend (contexto "notifications"). */
import type { AppNotification, Inbox } from '@/types/api';

import { api } from './api';

/** Avisos del usuario, del más reciente al más antiguo, con el total de no leídos. */
export function fetchInbox(): Promise<Inbox> {
  return api.get<Inbox>('/notifications/me');
}

/** Marca un aviso como leído y devuelve el aviso actualizado. */
export function markRead(notificationId: string): Promise<AppNotification> {
  return api.post<AppNotification>(`/notifications/${notificationId}/read`);
}

/** Marca todos los avisos como leídos y devuelve cuántos cambiaron. */
export function markAllRead(): Promise<{ updated: number }> {
  return api.post<{ updated: number }>('/notifications/me/read-all');
}
