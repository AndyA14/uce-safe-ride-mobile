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
      plugins: ['expo-font', 'expo-secure-store'],
};

export default config;
