// Colores de la app. Salen de la colección "Color" del Figma (modos Claro y Oscuro).
// Formato: #RRGGBB o #RRGGBBAA (React Native acepta los dos). No se agrega ni se cambia ningún valor,
// salvo el grupo driverCard en oscuro, que es adaptación propia.
// Regla de la línea gráfica: el rojo (status.danger) se usa solo para emergencias.

export const lightColors = {
  bg: { app: '#F4F6FB', surface: '#FFFFFF', surfaceAlt: '#F1F5F9', overlay: '#FFFFFF', onBrand1: '#1F4BAB', onBrand2: '#3860B5', scrim: '#001A5773' },
  text: { primary: '#0F172A', muted: '#526074', onBrand: '#FFFFFF' },
  border: { divider: '#E2E8F0', default: '#CBD5E1' },
  brand: { primary: '#0033A0', onPrimary: '#FFFFFF', header: '#003DA5', onHeader: '#FFFFFF', deep: '#001A57', mid: '#1A56DB', soft: '#E8EEFC', primary18: '#0033A02E' },
  accent: { soft: '#FFF6D6' },
  status: {
    warning: '#FFC107', onWarning: '#001F66', warningSoft: '#FFFBEB', warningStrong: '#92400E',
    danger: '#DC2626', onDanger: '#FFFFFF', dangerSoft: '#FEF2F2', dangerStrong: '#991B1B',
    success: '#15803D', onSuccess: '#FFFFFF', successSoft: '#ECFDF5', successStrong: '#065F46',
    info: '#2962FF', onInfo: '#FFFFFF', infoSoft: '#EEF3FF', infoStrong: '#1E3A8A', info18: '#2962FF2E',
  },
  // Fondo de DriverCard: degradado de start a end y círculo decorativo. En claro, los valores del Figma (los de brand
  // deep, primary y mid, y bg.onBrand1).
  driverCard: { start: '#001A57', middle: '#0033A0', end: '#1A56DB', glow: '#1F4BAB' },
  map: { land: '#F5F5F5', road: '#FFFFFF', roadMajor: '#FFFFFF', route: '#2962FF', water: '#DCE6F2', park: '#E3EFDC', school: '#DCE0E6', block: '#EEEEEE', label: '#6B6B6B' },
};

// Misma forma que el modo claro: si falta o sobra una clave, TypeScript avisa.
export type ColorTokens = { [G in keyof typeof lightColors]: Record<keyof (typeof lightColors)[G], string> };

export const darkColors: ColorTokens = {
  bg: { app: '#0A1020', surface: '#0F1A33', surfaceAlt: '#1B2740', overlay: '#0F1A33', onBrand1: '#273147', onBrand2: '#3A4358', scrim: '#00000059' },
  text: { primary: '#F8FAFC', muted: '#94A3B8', onBrand: '#FFFFFF' },
  border: { divider: '#1E2A44', default: '#33415E' },
  brand: { primary: '#FFC400', onPrimary: '#1A1A1A', header: '#0C111F', onHeader: '#FFFFFF', deep: '#060A14', mid: '#14213D', soft: '#16244A', primary18: '#FFC40038' },
  accent: { soft: '#3A2F05' },
  status: {
    warning: '#FFC400', onWarning: '#1A1A1A', warningSoft: '#2A2108', warningStrong: '#FCD34D',
    danger: '#DC2626', onDanger: '#FFFFFF', dangerSoft: '#2D1114', dangerStrong: '#FCA5A5',
    success: '#22C55E', onSuccess: '#052E16', successSoft: '#0B2A1C', successStrong: '#6EE7B7',
    info: '#5B8CFF', onInfo: '#FFFFFF', infoSoft: '#111C3D', infoStrong: '#93C5FD', info18: '#5B8CFF38',
  },
  // Desviación: el Figma no define la tarjeta en oscuro, y con brand.primary el degradado sería amarillo y el texto blanco
  // no se leería. Son los mismos azules del claro, más oscuros.
  driverCard: { start: '#000E30', middle: '#001F63', end: '#0F3A8C', glow: '#1A448F' },
  map: { land: '#212121', road: '#373737', roadMajor: '#454545', route: '#FFC400', water: '#0B0B0B', park: '#1F2A20', school: '#2C3038', block: '#2A2A2A', label: '#A3A3A3' },
};
