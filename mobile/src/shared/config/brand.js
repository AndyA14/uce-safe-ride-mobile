// Nombres de marca de la app: único lugar donde se definen.
// El nombre de la app es provisional (el equipo aún no define el final), por eso
// vive solo aquí. El nombre de la mascota viene del Figma (Kuntur/Avatar).
// Es .js (CommonJS) a propósito: app.config.ts lo carga con Node puro, que no
// entiende .ts. Los tipos están en brand.d.ts. No importa nada (ni alias).

module.exports = {
  brand: {
    /** Nombre visible de la app (provisional). */
    appName: 'Ñan',
    /** Nombre de la mascota, según el Figma (Kuntur/Avatar). */
    mascotName: 'Kuntur',
  },
};
