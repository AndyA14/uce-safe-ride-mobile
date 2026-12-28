import { Linking } from 'react-native';

// Solo desde una acción explícita y confirmada; nunca al solicitar permisos.
export function openEmergencyDialer(): Promise<void> {
  return Linking.openURL('tel:911').then(() => undefined);
}
