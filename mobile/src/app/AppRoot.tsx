// Raíz de la app: proveedores comunes, barra de estado y navegación. App.tsx solo la renderiza.
// SafeAreaProvider va por fuera de ThemeProvider (lo usan Screen y las plantillas).
import { StatusBar } from 'expo-status-bar';
import { useColorScheme, View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { darkColors, lightColors, ThemeProvider } from '@shared/theme';
import { ToastProvider } from '@shared/toast';

import { RootNavigator } from './navigation/RootNavigator';
import { getStatusBarStyle, getThemeMode } from './rootTheme';
import { SessionRoleProvider } from './session/useSessionRole';

export function AppRoot() {
  // ThemeProvider no dibuja nada hasta que cargan las fuentes. Por eso el modo se calcula
  // también aquí: el fondo y la barra de estado ya tienen el color del tema mientras cargan,
  // y no hay un destello de otro color antes de la primera pantalla.
  const mode = getThemeMode(useColorScheme());
  const background = mode === 'dark' ? darkColors.bg.app : lightColors.bg.app;

  return (
    <SafeAreaProvider>
      <View style={{ flex: 1, backgroundColor: background }}>
        <ThemeProvider>
          <SessionRoleProvider>
            {/* Los avisos se dibujan encima de la navegación. */}
            <ToastProvider>
              <RootNavigator />
            </ToastProvider>
          </SessionRoleProvider>
        </ThemeProvider>
      </View>
      <StatusBar style={getStatusBarStyle(mode)} />
    </SafeAreaProvider>
  );
}
