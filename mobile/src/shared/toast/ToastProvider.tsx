// Avisos de la app: ToastProvider dibuja un aviso a la vez encima de todo, y useToast() lo muestra.
// Un módulo usa useToast() desde '@shared/toast', sin importar nada de src/app.
// El aviso nuevo reemplaza al anterior.
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { Animated, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import type { IconName } from '@shared/ui/atoms';
import { Toast, UndoToast } from '@shared/ui/organisms';

import {
  TOAST_ANIMATION_MS,
  TOAST_DURATION_MS,
  UNDO_TOAST_DURATION_MS,
  getToastBottom,
  getToastMaxWidth,
  getUndoToastBottom,
  getUndoToastWidth,
} from './toastLayout';

export type ShowToastOptions = { icon: IconName; message: string };
export type ShowUndoToastOptions = { title: string; description: string; onUndo: () => void };

export type ToastApi = {
  /** Muestra un Toast que se va solo a los 3 s. */
  show: (options: ShowToastOptions) => void;
  /** Muestra un UndoToast que se va solo a los 5 s, o al tocar «Deshacer» (después de llamar a onUndo). */
  showUndo: (options: ShowUndoToastOptions) => void;
  /** Oculta el aviso visible, si hay uno. */
  hide: () => void;
};

type ToastItem =
  | ({ id: number; kind: 'toast' } & ShowToastOptions)
  | ({ id: number; kind: 'undo' } & ShowUndoToastOptions);

const ToastContext = createContext<ToastApi | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [item, setItem] = useState<ToastItem | null>(null);
  // No está en el Figma (no define animación): el aviso entra y sale con un fundido corto.
  const [opacity] = useState(() => new Animated.Value(0));
  const nextId = useRef(0);
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();

  const hide = useCallback(() => {
    Animated.timing(opacity, { toValue: 0, duration: TOAST_ANIMATION_MS, useNativeDriver: true }).start(
      ({ finished }) => {
        // Si otro aviso empezó mientras se iba este, la animación se corta y no se borra.
        if (finished) setItem(null);
      },
    );
  }, [opacity]);

  const show = useCallback((options: ShowToastOptions) => {
    nextId.current += 1;
    setItem({ id: nextId.current, kind: 'toast', ...options });
  }, []);

  const showUndo = useCallback((options: ShowUndoToastOptions) => {
    nextId.current += 1;
    setItem({ id: nextId.current, kind: 'undo', ...options });
  }, []);

  // Cada aviso nuevo entra con el fundido y se va solo al terminar su duración.
  useEffect(() => {
    if (!item) return;
    opacity.setValue(0);
    Animated.timing(opacity, { toValue: 1, duration: TOAST_ANIMATION_MS, useNativeDriver: true }).start();
    const duration = item.kind === 'undo' ? UNDO_TOAST_DURATION_MS : TOAST_DURATION_MS;
    const timer = setTimeout(hide, duration);
    return () => clearTimeout(timer);
  }, [item, opacity, hide]);

  const api = useMemo<ToastApi>(() => ({ show, showUndo, hide }), [show, showUndo, hide]);

  const bottom = item?.kind === 'undo' ? getUndoToastBottom(insets.bottom) : getToastBottom(insets.bottom);

  return (
    <ToastContext.Provider value={api}>
      <View style={{ flex: 1 }}>
        {children}
        {item ? (
          // Centrado y fijo sobre la BottomNav; no bloquea los toques fuera del aviso.
          <Animated.View
            pointerEvents="box-none"
            style={{ position: 'absolute', left: 0, right: 0, bottom, alignItems: 'center', opacity }}
          >
            {item.kind === 'toast' ? (
              <View key={item.id} style={{ maxWidth: getToastMaxWidth(width) }}>
                <Toast icon={item.icon} message={item.message} />
              </View>
            ) : (
              <View key={item.id} style={{ width: getUndoToastWidth(width) }}>
                <UndoToast
                  title={item.title}
                  description={item.description}
                  durationMs={UNDO_TOAST_DURATION_MS}
                  onUndo={() => {
                    item.onUndo();
                    hide();
                  }}
                />
              </View>
            )}
          </Animated.View>
        ) : null}
      </View>
    </ToastContext.Provider>
  );
}

export function useToast(): ToastApi {
  const api = useContext(ToastContext);
  if (!api) throw new Error('useToast debe usarse dentro de <ToastProvider>.');
  return api;
}
