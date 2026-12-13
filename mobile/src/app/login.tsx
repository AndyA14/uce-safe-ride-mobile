/** Pantalla de inicio de sesión con el correo institucional. */
import { useState } from 'react';
import { KeyboardAvoidingView, Platform, StyleSheet } from 'react-native';

import { AppText } from '@/components/AppText';
import { Button } from '@/components/Button';
import { Screen } from '@/components/Screen';
import { TextField } from '@/components/TextField';
import { ApiError } from '@/services/api';
import { useSession } from '@/store/session';
import { useTheme } from '@/theme';

export default function LoginScreen() {
  const { signIn } = useSession();
  const theme = useTheme();
  // Valores de los campos.
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  // Mensaje de error del servidor o de conexión, y si se está enviando.
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // El botón se habilita solo con correo y contraseña escritos.
  const canSubmit = email.trim().length > 0 && password.length > 0;

  /** Envía las credenciales; si son válidas el layout raíz abre la app. */
  async function handleSubmit() {
    if (!canSubmit || submitting) return;
    setSubmitting(true);
    setError(null);
    try {
      await signIn(email, password);
    } catch (e) {
      // 401: credenciales incorrectas. Otros: mensaje del servidor o de conexión.
      setError(e instanceof ApiError && e.status === 401 ? 'Correo o contraseña incorrectos.' : (e as Error).message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Screen centered>
      {/* Sube el formulario cuando aparece el teclado para que no tape los campos. */}
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={[styles.form, { gap: theme.space.lg }]}>
        <AppText variant="Display/Large" accessibilityRole="header">
          UCE Safe Ride
        </AppText>
        <AppText tone="secondary">Ingresa con tu correo institucional para ver tus viajes y avisos.</AppText>

        <TextField
          label="Correo institucional"
          placeholder="nombre@uce.edu.ec"
          value={email}
          onChangeText={setEmail}
          autoCapitalize="none"
          autoComplete="email"
          keyboardType="email-address"
          textContentType="username"
          returnKeyType="next"
        />
        <TextField
          label="Contraseña"
          value={password}
          onChangeText={setPassword}
          secureTextEntry
          autoComplete="current-password"
          textContentType="password"
          returnKeyType="go"
          onSubmitEditing={handleSubmit}
          error={error}
        />
        <Button label="Iniciar sesión" onPress={handleSubmit} loading={submitting} disabled={!canSubmit} />
      </KeyboardAvoidingView>
    </Screen>
  );
}

// El formulario ocupa el ancho disponible.
const styles = StyleSheet.create({ form: { alignSelf: 'stretch' } });
