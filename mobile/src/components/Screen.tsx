/** Plantilla de pantalla: fondo del tema, márgenes seguros (notch) y padding estándar. */
import type { ReactNode } from 'react';
import { StyleSheet } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { useTheme } from '@/theme';

/** Propiedades de la pantalla. */
interface ScreenProps {
  children: ReactNode;
  /** Centra el contenido verticalmente (útil en el inicio de sesión). */
  centered?: boolean;
}

export function Screen({ children, centered = false }: ScreenProps) {
  const theme = useTheme();
  return (
    <SafeAreaView
      style={[
        styles.root,
        { backgroundColor: theme.colors.bg.default, padding: theme.space.xl, gap: theme.space.lg },
        centered && styles.centered,
      ]}
    >
      {children}
    </SafeAreaView>
  );
}

// Ocupa toda la pantalla; opcionalmente centra el contenido.
const styles = StyleSheet.create({ root: { flex: 1 }, centered: { justifyContent: 'center' } });
