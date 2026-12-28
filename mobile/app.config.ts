import type { ExpoConfig } from 'expo/config';

// Ruta relativa: los alias (@shared) no funcionan en este archivo.
import { brand } from './src/shared/config/brand';

const config: ExpoConfig = {
  name: brand.appName,
  slug: 'uce-safe-ride',
  version: '0.1.0',
  orientation: 'default',
  userInterfaceStyle: 'automatic',
  ios: {
    supportsTablet: false,
    bundleIdentifier: 'ec.edu.uce.saferide',
  },
  android: {
    package: 'ec.edu.uce.saferide',
  },
  plugins: [
    'expo-font',
    'expo-secure-store',
    [
      'expo-location',
      {
        locationWhenInUsePermission: '$(PRODUCT_NAME) usa tu ubicación para mostrarte las paradas y rutas cercanas.',
        locationAlwaysAndWhenInUsePermission: false,
        locationAlwaysPermission: false,
        motionUsagePermission: false,
        locationFullAccuracyPermission: false,
        isIosBackgroundLocationEnabled: false,
        isAndroidBackgroundLocationEnabled: false,
      },
    ],
    [
      'expo-camera',
      {
        cameraPermission: '$(PRODUCT_NAME) usa tu cámara para escanear códigos QR y tomar fotografías.',
        microphonePermission: false,
        recordAudioAndroid: false,
      },
    ],
    'expo-notifications',
  ],
};

export default config;
