# Pruebas del frontend

Desde `mobile/`, ejecuta `npm ci` al clonar el proyecto o cuando cambie el archivo de dependencias `package-lock.json`. Para las pruebas actuales basta con Node y npm. Puedes dejar el backend y Expo apagados.

## Antes de abrir un PR

1. Trabaja en una rama por tarea, por ejemplo `feature/USR-86-calidad-frontend`.
2. Si cambias una regla, añade o ajusta el caso de prueba que demuestra el comportamiento esperado.
3. Ejecuta `npm run check`. El comando revisa los tipos con TypeScript, analiza el código con ESLint y ejecuta Jest. Si falla un paso, corrígelo y repite la comprobación.
4. Incluye la clave de Jira en los commits y el PR hacia `main`. Indica qué verificaste. Para cambios visuales, comprueba la interacción en el dispositivo e incluye evidencia y cualquier limitación.

## Durante el desarrollo

| Comando en mobile/ | Qué comprueba |
| --- | --- |
| `npm run typecheck` | Tipos de la aplicación y las pruebas |
| `npm run lint` | Reglas de ESLint para Expo, sin advertencias |
| `npm test` | Todas las pruebas de Jest |
| `npm test -- layout.test.ts` | Solo los casos de proporciones de pantalla |
| `npm test -- env.test.ts` | Solo la configuración de HTTP y WebSocket |

Los archivos de `tests/` siguen las rutas de `src/` e importan el código real. Por ejemplo, `tests/src/shared/theme/layout.test.ts` usa `getScreenShape` de `src/shared/theme/layout.ts`. Cada fila de la tabla de casos representa un tamaño de pantalla y el resultado esperado.

Para configurar la app en un teléfono consulta [la guía de arquitectura](ARQUITECTURA.md). Las pruebas de configuración usan direcciones de ejemplo y no hacen peticiones de red.
