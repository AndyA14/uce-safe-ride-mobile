import { Pressable, Text, View } from 'react-native';

import { spacing, useLayout, useTheme } from '@shared/theme';
import { Button, Icon, type IconName } from '@shared/ui/atoms';
import { PermissionIllustration, type PermissionKind } from '@shared/ui/organisms';
import { DetailTemplate } from '@shared/ui/templates';

type Benefit = {
  icon: IconName;
  label: string;
};

type PermissionContent = {
  step: number;
  title: string;
  description: string;
  benefits: readonly Benefit[];
  action: string;
  icon: IconName;
  privacy: string;
};

const SETTINGS_HINT = 'Puedes cambiarlo cuando quieras en Ajustes';

const CONTENT: Record<PermissionKind, PermissionContent> = {
  location: {
    step: 1,
    title: 'Activa tu ubicación',
    description: 'Usamos tu ubicación solo para mostrarte el bus más cercano y avisarte cuando llegue. Nunca para publicidad y nunca la vendemos.',
    benefits: [
      { icon: 'map-pin', label: 'Parada más cercana y rutas sugeridas' },
      { icon: 'clock', label: 'Tiempo estimado de llegada a tu parada' },
      { icon: 'shield-check', label: 'Compartir tu viaje si algo pasa' },
    ],
    action: 'Permitir ubicación',
    icon: 'map-pin',
    privacy: SETTINGS_HINT,
  },
  camera: {
    step: 2,
    title: 'Permite usar la cámara',
    description: 'La usamos para escanear el QR del carnet al abordar y para tu foto de perfil.',
    benefits: [
      { icon: 'scan-line', label: 'Validar abordaje con código QR' },
      { icon: 'camera', label: 'Foto de perfil y foto del bus' },
      { icon: 'lock', label: 'Nunca grabamos sin que lo sepas' },
    ],
    action: 'Permitir cámara',
    icon: 'camera',
    privacy: SETTINGS_HINT,
  },
  phone: {
    step: 3,
    title: 'Llamadas de emergencia',
    description: 'Abre el marcador para contactar a la central UCE, al conductor o al 911 desde el botón SOS.',
    benefits: [
      { icon: 'siren', label: 'SOS: abrir el marcador del 911' },
      { icon: 'phone', label: 'Contactar a la central de transporte' },
      { icon: 'users', label: 'Comunicarte con el conductor' },
    ],
    action: 'Continuar',
    icon: 'phone',
    privacy: 'Las llamadas se confirman en el teléfono',
  },
  notifications: {
    step: 4,
    title: 'No te pierdas tu bus',
    description: 'Te avisamos cuando tu ruta favorita sale, cuando el bus está cerca y si hay desvíos.',
    benefits: [
      { icon: 'bell', label: 'Tu bus está a 5 minutos' },
      { icon: 'star', label: 'Salida de tus rutas favoritas' },
      { icon: 'triangle-alert', label: 'Retrasos y cambios de ruta' },
    ],
    action: 'Activar notificaciones',
    icon: 'bell',
    privacy: SETTINGS_HINT,
  },
};

export type PermissionRequestScreenProps = {
  permission: PermissionKind;
  onAllow: () => void;
  onSkip: () => void;
  pending?: boolean;
};

function PermissionProgress({ step }: { step: number }) {
  const { colors, typography, radius } = useTheme();
  const { isPortrait } = useLayout();

  return (
    <View
      accessible
      accessibilityRole="progressbar"
      accessibilityValue={{ min: 0, max: 4, now: step, text: `Permiso ${step} de 4` }}
      style={{
        minHeight: isPortrait ? 100 : 40,
        paddingHorizontal: spacing.xl,
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}
    >
      <View style={{ flexDirection: 'row', gap: spacing.sm }}>
        {[1, 2, 3, 4].map((number) => (
          <View
            key={number}
            style={{
              width: number === step ? 28 : 8,
              height: 8,
              borderRadius: radius.full,
              backgroundColor: number <= step ? colors.brand.primary : colors.border.default,
            }}
          />
        ))}
      </View>
      <Text style={[typography.labelSmall, { color: colors.text.muted }]}>
        Permiso {step} de 4
      </Text>
    </View>
  );
}

function PermissionBenefit({ icon, label }: Benefit) {
  const { colors, typography, radius, elevation } = useTheme();

  return (
    <View style={{
      flexDirection: 'row',
      alignItems: 'center',
      gap: spacing.md,
      paddingHorizontal: 14,
      paddingVertical: 9,
      backgroundColor: colors.bg.surface,
      borderRadius: radius.md,
      ...elevation.elevation1,
    }}>
      <View style={{
        width: 36,
        height: 36,
        borderRadius: radius.md,
        backgroundColor: colors.brand.soft,
        alignItems: 'center',
        justifyContent: 'center',
      }}>
        <Icon name={icon} size={18} color={colors.brand.primary} />
      </View>
      <Text style={[typography.labelMedium, { flex: 1, color: colors.text.primary }]}>
        {label}
      </Text>
    </View>
  );
}

export function PermissionRequestScreen({
  permission,
  onAllow,
  onSkip,
  pending = false,
}: PermissionRequestScreenProps) {
  const { colors, typography } = useTheme();
  const content = CONTENT[permission];

  return (
    <DetailTemplate
      topBar={<PermissionProgress step={content.step} />}
      content={(
        <View style={{ gap: spacing.lg }}>
          <View style={{ alignItems: 'center' }}>
            <PermissionIllustration permission={permission} state="request" size={150} />
          </View>
          <View style={{ gap: 10 }}>
            <Text
              accessibilityRole="header"
              style={[typography.displayLarge, { color: colors.text.primary, textAlign: 'center' }]}
            >
              {content.title}
            </Text>
            <Text style={[typography.bodyMedium, { color: colors.text.muted, textAlign: 'center' }]}>
              {content.description}
            </Text>
            <View style={{ gap: 10, paddingTop: spacing.sm }}>
              {content.benefits.map((benefit) => (
                <PermissionBenefit key={benefit.label} {...benefit} />
              ))}
            </View>
          </View>
        </View>
      )}
      action={(
        <View>
          <Button
            label={pending ? 'Un momento…' : content.action}
            icon={content.icon}
            onPress={onAllow}
            disabled={pending}
          />
          <Pressable
            accessibilityRole="button"
            accessibilityState={{ disabled: pending }}
            disabled={pending}
            onPress={onSkip}
            style={{ minHeight: 44, alignItems: 'center', justifyContent: 'center' }}
          >
            <Text style={[typography.labelLarge, { color: colors.text.muted, opacity: pending ? 0.5 : 1 }]}>
              Ahora no
            </Text>
          </Pressable>
          <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 6 }}>
            <Icon name="lock" size={12} color={colors.text.muted} />
            <Text style={[typography.caption, { color: colors.text.muted, textAlign: 'center', flexShrink: 1 }]}>
              {content.privacy}
            </Text>
          </View>
        </View>
      )}
    />
  );
}
