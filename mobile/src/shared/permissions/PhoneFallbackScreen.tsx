import { Alert } from 'react-native';

import { useToast } from '@shared/toast';
import { ListItem } from '@shared/ui/molecules';

import { PermissionFallbackScreen } from './PermissionFallbackScreen';
import { openEmergencyDialer } from './phoneCalls';

type Props = {
  onContinue: () => void;
  onSettings?: () => void;
};

export function PhoneFallbackScreen({ onContinue, onSettings }: Props) {
  const toast = useToast();

  function confirmEmergencyDialer() {
    Alert.alert(
      'Abrir teléfono',
      'El 911 es para emergencias reales. ¿Quieres abrir el teléfono del dispositivo?',
      [
        { text: 'Cancelar', style: 'cancel' },
        {
          text: 'Abrir teléfono',
          onPress: () => {
            void openEmergencyDialer().catch(() => {
              toast.show({ icon: 'triangle-alert', message: 'No pudimos abrir el teléfono.' });
            });
          },
        },
      ],
    );
  }

  return (
    <PermissionFallbackScreen
      permission="phone"
      title="No podemos llamar por ti"
      description="Puedes continuar sin configurar las llamadas. Ante una emergencia, usa el teléfono de tu dispositivo."
      alternativeTitle="Alternativas de contacto"
      actionLabel="Continuar sin llamada"
      actionIcon="arrow-right"
      onContinue={onContinue}
      settingsLabel="Ver permisos"
      onSettings={onSettings}
    >
      <ListItem icon="siren" title="SOS por la app" description="Pendiente de integración con el servicio de alertas." />
      <ListItem icon="phone" title="911 · Emergencias" description="Abrir teléfono con confirmación previa" showChevron onPress={confirmEmergencyDialer} />
      <ListItem icon="bus" title="Central de transporte UCE" description="Contacto pendiente de confirmación." />
    </PermissionFallbackScreen>
  );
}
