# USR-51 — Permisos y contingencias del estudiante

## Capas y dependencias

- `app/navigation/permissionFlow.ts`: decisión pura de la siguiente pantalla.
- `app/navigation/StudentPermissionFlow.tsx`: composición de vistas, solicitudes y navegación.
- `shared/permissions/devicePermissions.ts`: adaptador de Expo; consultar no solicita autorización.
- `shared/permissions/permissionOverview.ts`: lectura de estados reales del sistema, incluso si falla una consulta.
- `shared/permissions/*Screen.tsx`: vistas reutilizables; consumen componentes de Atomic Design y reciben acciones por props.
- `shared/connectivity/`: clasificación de conectividad y suscripción a NetInfo.
- `modules/riders/presentation/StudentOfflineScreen.tsx`: estado sin conexión del estudiante. La conexión a esta vista se realiza en `app/navigation/StudentMapTab.tsx`, sin depender de app/ desde el módulo.
- `tests/src/`: pruebas en la estructura equivalente a los archivos de producción.

## Alcance y límites

La ubicación es de primer plano; ubicación autorizada no significa servicio de ubicación activo. La cámara se usa sin audio. La notificación provisional es diferente de una denegación. Un estado desconocido no implica falta de conexión ni denegación.

El flujo y el panel tienen una entrada de desarrollo en Perfil (estudiante); no sustituyen el onboarding o la navegación de producción de otros tickets.

La búsqueda manual utiliza paradas de ejemplo identificadas como tales; la selección no se persiste ni modifica un viaje real. El código de seis dígitos solo verifica formato, no autoriza un abordaje. Teléfono no necesita permiso adicional para abrir el marcador; no se realiza una llamada automática. El 911 exige confirmación y no debe probarse realizando una llamada real. SOS y el número de la central no se presentan como servicios operativos hasta tener la integración y contacto confirmados.

Sin conectividad, la pestaña Mapa muestra una contingencia y permite reintentar; la BottomNav sigue disponible. No se afirma que hay horarios guardados si aún no existe una fuente persistida de horarios. El mapa vuelve cuando se recupera la conectividad o esta deja de estar confirmada como offline. El caché real de horarios, el registro de push remoto, la integración real de abordaje, SOS y datos de viaje son trabajo posterior.

## Verificación

Desde la raíz: `npm --prefix mobile run check`. Mantener TypeScript, ESLint y Jest sin errores.

Prueba manual en un dispositivo Android/iOS con una compilación de desarrollo que incluya los plugins nativos:

1. En Perfil del estudiante, abrir **Probar permisos**; aceptar y omitir distintas solicitudes. Para repetir, restablecer permisos en Ajustes.
2. Denegar ubicación, buscar una parada de ejemplo y continuar. Probar también ubicación autorizada con GPS apagado.
3. Denegar cámara: probar código vacío, seis dígitos y formato incorrecto.
4. Omitir teléfono y continuar. En el diálogo del 911, elegir **Cancelar**; no realizar llamadas de prueba.
5. Denegar notificaciones: comprobar el regreso al inicio.
6. Abrir **Panel de permisos**, seleccionar una fila, consultar estados y regresar de Ajustes; revisar que no se soliciten permisos al montar el panel.
7. En Mapa, desconectar Wi-Fi y datos móviles, comprobar la pantalla sin conexión y reintentar; reconectar y verificar el regreso al mapa.
8. Revisar textos, lectura accesible y tamaños de pantalla junto al Figma.

Expo Go puede permitir una vista preliminar si su SDK coincide. Para evaluar permisos, configuración de plugins y notificaciones de forma representativa usar una compilación de desarrollo propia; los tests automatizados simulan respuestas nativas, no sustituyen estas comprobaciones.
