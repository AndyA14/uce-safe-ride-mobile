import type { BoxShadowValue } from 'react-native';

// Sombras de la app (estilos de efecto del Figma). Se aplican con la propiedad `boxShadow` de React Native.
// Formato de color: #RRGGBBAA.
const shadow = (offsetY: number, blurRadius: number, color: string, offsetX = 0): BoxShadowValue[] => [
  { offsetX, offsetY, blurRadius, spreadDistance: 0, color },
];

export const elevation = {
  elevation1: { boxShadow: shadow(1, 2, '#0F172A0F') },
  elevation2: { boxShadow: shadow(8, 32, '#0033A01A') },
  elevation3: { boxShadow: shadow(12, 48, '#1F268738') },
  glowAccent: { boxShadow: shadow(8, 32, '#FFC10773') },
  glowLive: { boxShadow: shadow(0, 14, '#2962FF99') },
  glowPrimary: { boxShadow: shadow(12, 32, '#0033A059') },
  glowStatus: { boxShadow: shadow(0, 6, '#21C45EB2') },
};

export type ElevationToken = keyof typeof elevation;
