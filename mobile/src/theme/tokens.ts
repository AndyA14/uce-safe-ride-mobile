/**
 * Tokens de diseño: la única fuente de colores, espacios, radios y tipografía de la app.
 *
 * Los nombres siguen la convención compartida con Figma (color/bg/*, space/*, radius/*...).
 * Ningún componente escribe un color o un tamaño a mano: todo sale de aquí.
 * Cada color tiene valor en modo claro y oscuro. Contraste comprobado (WCAG AA): texto ≥ 4.5:1
 * y bordes de campos ≥ 3:1 sobre el fondo, en los dos modos.
 */

/** Colores de un modo (claro u oscuro). */
export interface ColorTokens {
  /** Fondos: pantalla, tarjetas/campos y superficies elevadas. */
  bg: { default: string; subtle: string; elevated: string };
  /** Texto: principal, secundario y sobre el color de marca. */
  text: { primary: string; secondary: string; onBrand: string };
  /** Bordes: normal y de foco (campo seleccionado). */
  border: { default: string; focus: string };
  /** Color institucional (azul UCE) para acciones principales. */
  brand: { primary: string; pressed: string };
  /** Estados: error. -soft es el fondo del mensaje y -strong el texto. */
  status: { danger: string; dangerSoft: string; dangerStrong: string };
}

/** Modo claro. */
const light: ColorTokens = {
  bg: { default: '#FFFFFF', subtle: '#F4F6FA', elevated: '#FFFFFF' },
  text: { primary: '#0F172A', secondary: '#475569', onBrand: '#FFFFFF' },
  border: { default: '#7C879A', focus: '#0B3D91' },
  brand: { primary: '#0B3D91', pressed: '#082D6B' },
  status: { danger: '#B42318', dangerSoft: '#FEF3F2', dangerStrong: '#912018' },
};

/** Modo oscuro. */
const dark: ColorTokens = {
  bg: { default: '#0B1220', subtle: '#111A2E', elevated: '#18233B' },
  text: { primary: '#E5E7EB', secondary: '#A3AEC2', onBrand: '#0B1220' },
  border: { default: '#64748B', focus: '#7FA6F5' },
  brand: { primary: '#7FA6F5', pressed: '#A3BFF8' },
  status: { danger: '#F97066', dangerSoft: '#3A1513', dangerStrong: '#FDA29B' },
};

/** Colores por modo. */
export const colors = { light, dark };

/** Escala de espacios (space/2xs … space/3xl), en puntos. */
export const space = { '2xs': 2, xs: 4, sm: 8, md: 12, lg: 16, xl: 24, '2xl': 32, '3xl': 48 } as const;

/** Radios de las esquinas (radius/sm … radius/full). */
export const radius = { sm: 6, md: 10, lg: 14, xl: 20, '2xl': 28, full: 999 } as const;

/** Altura mínima de cualquier elemento táctil (accesibilidad: ≥ 44×44). */
export const touchTarget = 48;

/** Estilos de texto (tamaño, interlineado y peso). Escalan con el tamaño de letra del sistema. */
export const typography = {
  'Display/Large': { fontSize: 30, lineHeight: 36, fontWeight: '700' },
  'Title/Medium': { fontSize: 20, lineHeight: 26, fontWeight: '600' },
  'Body/Medium': { fontSize: 16, lineHeight: 22, fontWeight: '400' },
  'Body/Small': { fontSize: 14, lineHeight: 20, fontWeight: '400' },
  'Label/Medium': { fontSize: 16, lineHeight: 20, fontWeight: '600' },
  'Label/Small': { fontSize: 14, lineHeight: 18, fontWeight: '600' },
  Caption: { fontSize: 12, lineHeight: 16, fontWeight: '400' },
} as const;

/** Nombre de un estilo de texto, por ejemplo 'Body/Medium'. */
export type TypographyToken = keyof typeof typography;
