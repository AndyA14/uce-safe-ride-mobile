/** Layout de las pantallas con sesión iniciada: navegación en pila con encabezado. */
import { Stack } from 'expo-router';

import { useTheme } from '@/theme';

export default function AppLayout() {
  const theme = useTheme();
  return (
    <Stack
      screenOptions={{
        // Colores del encabezado tomados del tema (funcionan en claro y oscuro).
        headerStyle: { backgroundColor: theme.colors.bg.default },
        headerTintColor: theme.colors.brand.primary,
        headerTitleStyle: { color: theme.colors.text.primary },
        contentStyle: { backgroundColor: theme.colors.bg.default },
      }}
    >
      <Stack.Screen name="index" options={{ title: 'UCE Safe Ride' }} />
      <Stack.Screen name="notifications" options={{ title: 'Avisos' }} />
    </Stack>
  );
}
