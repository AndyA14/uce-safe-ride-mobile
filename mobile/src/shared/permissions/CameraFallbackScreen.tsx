import { useState } from 'react';

import { InputField } from '@shared/ui/molecules';

import { isBoardingCode } from './boardingCode';
import { PermissionFallbackScreen } from './PermissionFallbackScreen';

type Props = {
  onContinue: (hasValidFormat: boolean) => void;
  onSettings: () => void;
};

export function CameraFallbackScreen({ onContinue, onSettings }: Props) {
  const [code, setCode] = useState('');
  const [showError, setShowError] = useState(false);
  const hasInput = code.trim().length > 0;

  function continueWithoutCamera() {
    if (hasInput && !isBoardingCode(code)) {
      setShowError(true);
      return;
    }
    // No se valida un abordaje real en este flujo de permisos.
    onContinue(hasInput);
  }

  return (
    <PermissionFallbackScreen
      permission="camera"
      title="No podemos escanear el QR"
      description="Sin la cámara, puedes usar el código de 6 dígitos que aparece bajo el QR del estudiante."
      alternativeTitle="Validación manual"
      actionLabel={hasInput ? 'Comprobar código' : 'Continuar sin cámara'}
      actionIcon="user-check"
      onContinue={continueWithoutCamera}
      settingsLabel="Activar cámara en Ajustes"
      onSettings={onSettings}
    >
      <InputField
        label="Código de abordaje"
        icon="qr-code"
        helperText="Solo se comprueba el formato."
        error={showError ? 'Ingresa un código de 6 dígitos.' : undefined}
        placeholder="482 913"
        value={code}
        keyboardType="number-pad"
        maxLength={7}
        onChangeText={(value) => {
          setCode(value);
          setShowError(false);
        }}
      />
    </PermissionFallbackScreen>
  );
}
