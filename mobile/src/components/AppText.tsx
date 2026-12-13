/** Átomo de texto: aplica un estilo tipográfico y un color del tema. */
import { Text, type TextProps } from 'react-native';

import { useTheme, type TypographyToken } from '@/theme';

/** Propiedades del texto. */
interface AppTextProps extends TextProps {
  /** Estilo tipográfico (por defecto 'Body/Medium'). */
  variant?: TypographyToken;
  /** Color del tema: texto principal, secundario o de error. */
  tone?: 'primary' | 'secondary' | 'danger';
}

export function AppText({ variant = 'Body/Medium', tone = 'primary', style, ...props }: AppTextProps) {
  const theme = useTheme();
  // Color según el tono pedido.
  const color =
    tone === 'danger' ? theme.colors.status.dangerStrong : tone === 'secondary' ? theme.colors.text.secondary : theme.colors.text.primary;
  return <Text {...props} style={[theme.typography[variant], { color }, style]} />;
}
