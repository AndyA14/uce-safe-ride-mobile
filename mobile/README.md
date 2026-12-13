# App móvil de UCE Safe Ride

App en React Native con Expo (SDK 58) y TypeScript para estudiantes y conductores de la UCE.

## Cómo ejecutarla

```bash
cd mobile
npm install
cp .env.example .env        # pon la IP de tu PC en EXPO_PUBLIC_API_URL
npx expo start
```

El backend debe estar corriendo (`uvicorn app.main:app --host 0.0.0.0 --reload` en `backend/`) para que el teléfono lo alcance por la red Wi-Fi.

Comprobación de tipos: `npm run typecheck` (GitHub Actions la ejecuta en cada PR que toca `mobile/`).

## Estructura

```
src/
├── app/                    # pantallas (expo-router: una ruta por archivo)
│   ├── _layout.tsx         # sesión, rutas protegidas y notificaciones push
│   ├── login.tsx           # inicio de sesión
│   └── (app)/              # pantallas con sesión iniciada
│       ├── index.tsx       # inicio
│       └── notifications.tsx  # bandeja de avisos
├── components/             # átomos y moléculas (AppText, Button, TextField, Screen, NotificationItem)
├── hooks/                  # usePushNotifications
├── services/               # llamadas al backend, almacenamiento seguro y push
├── store/                  # contexto de sesión
├── theme/                  # tokens de diseño (claro y oscuro) y useTheme()
└── types/                  # tipos de las respuestas del backend
```

Reglas de la interfaz:
- Los colores, espacios, radios y textos salen de `src/theme/tokens.ts`; no se escriben a mano.
- Todo funciona en modo claro y oscuro. El contraste está comprobado: texto ≥ 4.5:1 y bordes de campos ≥ 3:1.
- Las áreas táctiles miden al menos 48 pt, y los estados se indican con texto, no solo con color.

## Sesión

El token JWT se guarda en `expo-secure-store` (Keychain/Keystore). Al abrir la app se valida con `GET /auth/me`. Si cualquier petición responde 401 (token vencido o cuenta desactivada), la sesión se cierra y vuelve el inicio de sesión.

## Notificaciones push

1. Al iniciar sesión, la app pide permiso, obtiene el token de Expo y lo registra con `POST /notifications/me/devices`.
2. Cuando el backend crea un aviso (reserva confirmada, bus en camino, viaje cancelado…), lo envía a ese token mediante Expo.
3. Al tocar la notificación se abre la bandeja de avisos.
4. Al cerrar sesión, el teléfono se da de baja (`DELETE /notifications/me/devices/{id}`).

### Para probarlas

Las push remotas **no funcionan en Expo Go ni en emuladores**. Hace falta un teléfono real con una *build de desarrollo*:

```bash
npm install -g eas-cli
eas login
eas init                    # crea el proyecto en expo.dev y escribe extra.eas.projectId en app.json
eas build --profile development --platform android
```

Instala en el teléfono el APK que genera EAS y ejecuta `npx expo start`. En iOS hace falta una cuenta de Apple Developer. Sin `projectId`, la app funciona igual pero no registra el teléfono (en la consola aparece `missing-project-id`).

Para enviar una prueba sin pasar por el backend, usa la herramienta https://expo.dev/notifications con el token que aparece en la consola.
