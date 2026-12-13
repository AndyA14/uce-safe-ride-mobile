/** Pantalla de inicio con sesión iniciada: saludo, acceso a los avisos y cierre de sesión. */
import { useRouter } from 'expo-router';
import { useState } from 'react';

import { AppText } from '@/components/AppText';
import { Button } from '@/components/Button';
import { Screen } from '@/components/Screen';
import { useSession } from '@/store/session';

export default function HomeScreen() {
  const { user, signOut } = useSession();
  const router = useRouter();
  // Evita pulsar dos veces "Cerrar sesión" mientras se procesa.
  const [signingOut, setSigningOut] = useState(false);

  /** Cierra la sesión; el layout raíz vuelve solo a la pantalla de inicio de sesión. */
  async function handleSignOut() {
    setSigningOut(true);
    try {
      await signOut();
    } finally {
      setSigningOut(false);
    }
  }

  return (
    <Screen>
      <AppText variant="Title/Medium" accessibilityRole="header">
        Hola, {user?.full_name.split(' ')[0]}
      </AppText>
      <AppText tone="secondary">{user?.email}</AppText>
      <Button label="Ver mis avisos" onPress={() => router.push('/notifications')} />
      <Button label="Cerrar sesión" variant="secondary" onPress={handleSignOut} loading={signingOut} />
    </Screen>
  );
}
