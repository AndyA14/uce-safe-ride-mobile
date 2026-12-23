// Ícono, botón y textos por defecto de cada estado de ScreenState, según el Figma (variantes "Estado").
// Lógica pura: no importa el tema ni componentes, para poder probarla (IconName y ButtonVariant solo son tipos).
import type { ButtonVariant, IconName } from '@shared/ui/atoms';

export type ScreenStateKind = 'empty' | 'error' | 'offline' | 'location';

export type ScreenStateConfig = {
  /** Ícono de la ilustración. */
  icon: IconName;
  buttonVariant: ButtonVariant;
  /** Ícono del botón, antes del texto. */
  buttonIcon: IconName;
  /** Textos del Figma, usados por defecto. */
  title: string;
  message: string;
  actionLabel: string;
};

// Desviación del Figma: allí el mensaje de offline trae la hora fija ("06:20"), pero es un dato.
// Llega por savedAt; si no llega, el mensaje va sin hora.
function getOfflineMessage(savedAt?: string): string {
  return savedAt ? `Mostramos los horarios guardados a las ${savedAt}.` : 'Mostramos los horarios guardados.';
}

/** Configuración de un estado. `savedAt` (por ejemplo "06:20") solo se usa en offline. */
export function getScreenStateConfig(state: ScreenStateKind, savedAt?: string): ScreenStateConfig {
  switch (state) {
    case 'empty':
      return {
        icon: 'ticket',
        buttonVariant: 'primary',
        buttonIcon: 'route',
        title: 'Aún no tienes reservas',
        message: 'Reserva tu asiento en una ruta y aparecerá aquí.',
        actionLabel: 'Ver rutas',
      };
    case 'error':
      return {
        icon: 'triangle-alert',
        buttonVariant: 'secondary',
        buttonIcon: 'history',
        title: 'No pudimos cargar las rutas',
        message: 'Revisa tu conexión e inténtalo otra vez.',
        actionLabel: 'Reintentar',
      };
    case 'offline':
      return {
        icon: 'wifi-off',
        buttonVariant: 'secondary',
        buttonIcon: 'history',
        title: 'Estás sin conexión',
        message: getOfflineMessage(savedAt),
        actionLabel: 'Reintentar',
      };
    case 'location':
      return {
        icon: 'locate-fixed',
        buttonVariant: 'primary',
        buttonIcon: 'settings',
        title: 'Activa tu ubicación',
        message: 'La usamos para mostrarte el bus y tu parada más cercana.',
        actionLabel: 'Abrir ajustes',
      };
  }
}
