// Radios de esquina de la app (colección "Radius" del Figma), en px.
export const radius = {
  sm: 8,
  md: 14,
  lg: 20,
  xl: 28,
  '2xl': 40,
  full: 999,
} as const;

export type RadiusToken = keyof typeof radius;
