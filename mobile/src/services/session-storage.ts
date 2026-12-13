/**
 * Guarda la sesión en el almacenamiento seguro del teléfono (Keychain en iOS,
 * Keystore en Android) para no pedir el inicio de sesión cada vez que se abre la app.
 */
import * as SecureStore from 'expo-secure-store';

// Claves con las que se guardan los datos. SecureStore solo acepta letras, números, ".", "-" y "_".
const TOKEN_KEY = 'saferide.access_token';
const PUSH_DEVICE_KEY = 'saferide.push_device_id';

/** Lee el token de acceso guardado (null si nunca se inició sesión o se cerró). */
export function loadAccessToken(): Promise<string | null> {
  return SecureStore.getItemAsync(TOKEN_KEY);
}

/** Guarda el token de acceso tras iniciar sesión. */
export function saveAccessToken(token: string): Promise<void> {
  return SecureStore.setItemAsync(TOKEN_KEY, token);
}

/** Lee el id del teléfono registrado para push (lo devuelve el backend al registrarlo). */
export function loadPushDeviceId(): Promise<string | null> {
  return SecureStore.getItemAsync(PUSH_DEVICE_KEY);
}

/** Guarda el id del teléfono registrado para poder darlo de baja al cerrar sesión. */
export function savePushDeviceId(deviceId: string): Promise<void> {
  return SecureStore.setItemAsync(PUSH_DEVICE_KEY, deviceId);
}

/** Borra todo lo guardado de la sesión (al cerrar sesión). */
export async function clearSession(): Promise<void> {
  await Promise.all([SecureStore.deleteItemAsync(TOKEN_KEY), SecureStore.deleteItemAsync(PUSH_DEVICE_KEY)]);
}
