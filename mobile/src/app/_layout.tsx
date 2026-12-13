/**
 * Layout raíz de expo-router: envuelve todas las pantallas de la app.
 *
 * expo-router crea una ruta por cada archivo dentro de src/app/ (por ejemplo,
 * src/app/index.tsx es la pantalla "/"). Este archivo define el contenedor común.
 */
import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

/** Navegación en pila (cada pantalla nueva se apila sobre la anterior). */
export default function RootLayout() {
  return (
    <>
      <Stack screenOptions={{ headerShown: false }} />
      {/* Barra de estado del sistema con colores automáticos según el tema. */}
      <StatusBar style="auto" />
    </>
  );
}
