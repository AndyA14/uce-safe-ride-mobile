/**
 * Layout raíz de expo-router: envuelve todas las pantallas de la app.
 *
 * expo-router crea una ruta por cada archivo dentro de src/app/. Este layout decide qué
 * grupo de pantallas se puede abrir según la sesión:
 * - sin sesión: solo "login".
 * - con sesión: el grupo "(app)" (los paréntesis indican que no forma parte de la URL).
 */
import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { ActivityIndicator } from 'react-native';

import { Screen } from '@/components/Screen';
import { usePushNotifications } from '@/hooks/usePushNotifications';
import { configureForegroundNotifications } from '@/services/push';
import { SessionProvider, useSession } from '@/store/session';
import { useTheme } from '@/theme';

// Cómo se muestran los avisos que llegan con la app abierta (se configura una sola vez).
configureForegroundNotifications();

/** Navegador que protege las pantallas según el estado de la sesión. */
function RootNavigator() {
  const { status } = useSession();
  const theme = useTheme();
  // Registra el teléfono para push al iniciar sesión y abre los avisos al tocar una notificación.
  usePushNotifications();

  // Mientras se valida el token guardado se muestra una carga, no el login.
  if (status === 'loading') {
    return (
      <Screen centered>
        <ActivityIndicator size="large" color={theme.colors.brand.primary} accessibilityLabel="Cargando la sesión" />
      </Screen>
    );
  }

  const signedIn = status === 'signedIn';
  return (
    <Stack screenOptions={{ headerShown: false }}>
      {/* Pantallas de la app: solo con sesión iniciada. */}
      <Stack.Protected guard={signedIn}>
        <Stack.Screen name="(app)" />
      </Stack.Protected>
      {/* Inicio de sesión: solo sin sesión. Al iniciar sesión se pasa solo a "(app)". */}
      <Stack.Protected guard={!signedIn}>
        <Stack.Screen name="login" />
      </Stack.Protected>
    </Stack>
  );
}

export default function RootLayout() {
  return (
    <SessionProvider>
      <RootNavigator />
      {/* Barra de estado del sistema con colores automáticos según el tema. */}
      <StatusBar style="auto" />
    </SessionProvider>
  );
}
