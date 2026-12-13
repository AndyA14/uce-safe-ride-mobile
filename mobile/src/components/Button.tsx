/** Átomo de botón principal: ocupa todo el ancho, muestra carga y se desactiva mientras tanto. */
import { ActivityIndicator, Pressable, StyleSheet, Text } from 'react-native';

import { useTheme } from '@/theme';

/** Propiedades del botón. */
interface ButtonProps {
  /** Texto del botón. */
  label: string;
  /** Acción al pulsarlo. */
  onPress: () => void;
  /** Muestra un indicador de carga y bloquea el botón. */
  loading?: boolean;
  /** Bloquea el botón (por ejemplo, si faltan datos). */
  disabled?: boolean;
  /** 'primary' con fondo de marca; 'secondary' solo con borde. */
  variant?: 'primary' | 'secondary';
}

export function Button({ label, onPress, loading = false, disabled = false, variant = 'primary' }: ButtonProps) {
  const theme = useTheme();
  // Mientras carga también se bloquea para evitar dobles envíos.
  const inactive = disabled || loading;
  const primary = variant === 'primary';
  const textColor = primary ? theme.colors.text.onBrand : theme.colors.brand.primary;

  return (
    <Pressable
      onPress={onPress}
      disabled={inactive}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled: inactive, busy: loading }}
      style={({ pressed }) => [
        styles.base,
        {
          minHeight: theme.touchTarget,
          borderRadius: theme.radius.md,
          paddingHorizontal: theme.space.lg,
          backgroundColor: primary ? (pressed ? theme.colors.brand.pressed : theme.colors.brand.primary) : 'transparent',
          borderColor: theme.colors.brand.primary,
          // Atenúa el botón desactivado; el estado también se anuncia al lector de pantalla.
          opacity: inactive && !loading ? 0.5 : 1,
        },
      ]}
    >
      {loading ? (
        <ActivityIndicator color={textColor} accessibilityLabel="Cargando" />
      ) : (
        <Text style={[theme.typography['Label/Medium'], { color: textColor }]}>{label}</Text>
      )}
    </Pressable>
  );
}

// Estructura fija del botón (los colores y tamaños vienen del tema).
const styles = StyleSheet.create({
  base: { alignItems: 'center', justifyContent: 'center', borderWidth: 1, alignSelf: 'stretch' },
});
