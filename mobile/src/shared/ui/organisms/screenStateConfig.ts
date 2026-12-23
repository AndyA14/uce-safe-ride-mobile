// Ícono y variante del botón de cada estado de ScreenState, según el Figma (variantes "Estado").
// Lógica pura: no importa el tema ni componentes, para poder probarla (IconName y ButtonVariant solo son tipos).
import type { ButtonVariant, IconName } from '@shared/ui/atoms';

export type ScreenStateKind = 'empty' | 'error' | 'offline' | 'location';

export type ScreenStateConfig = { icon: IconName; buttonVariant: ButtonVariant };

const CONFIG: Record<ScreenStateKind, ScreenStateConfig> = {
  empty: { icon: 'ticket', buttonVariant: 'primary' },
  error: { icon: 'triangle-alert', buttonVariant: 'secondary' },
  offline: { icon: 'wifi-off', buttonVariant: 'secondary' },
  location: { icon: 'locate-fixed', buttonVariant: 'primary' },
};

/** Ícono de la ilustración y variante del botón para un estado. */
export function getScreenStateConfig(state: ScreenStateKind): ScreenStateConfig {
  return CONFIG[state];
}
