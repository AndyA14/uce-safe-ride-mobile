// Tipografía de la app. Sale de los estilos de texto del Figma.
// Atkinson Hyperlegible Next: títulos, display y números. Inter: textos y etiquetas.
// Los nombres son los que registran los paquetes @expo-google-fonts (se cargan en el ThemeProvider).
// No se usa fontWeight: en React Native cada peso es una fuente distinta.
// letterSpacing: el Figma lo da en %; aquí está convertido a px (porcentaje x tamaño de letra).

export const fontFamily = {
  atkinsonBold: 'AtkinsonHyperlegibleNext_700Bold',
  atkinsonExtraBold: 'AtkinsonHyperlegibleNext_800ExtraBold',
  interRegular: 'Inter_400Regular',
  interMedium: 'Inter_500Medium',
  interSemiBold: 'Inter_600SemiBold',
  interBold: 'Inter_700Bold',
} as const;

export type TextStyleToken = {
  fontFamily: string;
  fontSize: number;
  lineHeight: number;
  letterSpacing: number;
};

export const typography = {
  displayHero: { fontFamily: fontFamily.atkinsonExtraBold, fontSize: 36, lineHeight: 40, letterSpacing: -0.36 },
  displayLarge: { fontFamily: fontFamily.atkinsonExtraBold, fontSize: 28, lineHeight: 34, letterSpacing: -0.14 },
  titleLarge: { fontFamily: fontFamily.atkinsonBold, fontSize: 22, lineHeight: 28, letterSpacing: -0.11 },
  titleMedium: { fontFamily: fontFamily.atkinsonBold, fontSize: 17, lineHeight: 22, letterSpacing: 0 },
  bodyLarge: { fontFamily: fontFamily.interRegular, fontSize: 16, lineHeight: 24, letterSpacing: 0 },
  bodyMedium: { fontFamily: fontFamily.interRegular, fontSize: 15, lineHeight: 20, letterSpacing: 0 },
  labelLarge: { fontFamily: fontFamily.interBold, fontSize: 16, lineHeight: 20, letterSpacing: 0 },
  labelMedium: { fontFamily: fontFamily.interSemiBold, fontSize: 14, lineHeight: 18, letterSpacing: 0 },
  labelSmall: { fontFamily: fontFamily.interSemiBold, fontSize: 13, lineHeight: 16, letterSpacing: 0 },
  caption: { fontFamily: fontFamily.interMedium, fontSize: 13, lineHeight: 16, letterSpacing: 0 },
  // En el Figma el interlineado de Overline (12) es menor que la letra (13). Se respeta tal cual.
  overline: { fontFamily: fontFamily.interSemiBold, fontSize: 13, lineHeight: 12, letterSpacing: 0 },
  numericEta: { fontFamily: fontFamily.atkinsonExtraBold, fontSize: 44, lineHeight: 44, letterSpacing: -0.88 },
  numericStat: { fontFamily: fontFamily.atkinsonExtraBold, fontSize: 26, lineHeight: 30, letterSpacing: -0.26 },
} satisfies Record<string, TextStyleToken>;

export type TypographyVariant = keyof typeof typography;
