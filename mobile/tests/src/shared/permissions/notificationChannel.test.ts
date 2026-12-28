import { isRunningInExpoGo, PermissionStatus, type PermissionResponse } from 'expo';
import { getPermissionsAsync, requestPermissionsAsync, setNotificationChannelAsync } from 'expo-notifications';
import { Platform } from 'react-native';

import { requestDevicePermission } from '@shared/permissions/devicePermissions';

jest.mock('expo', () => ({
  ...jest.requireActual('expo'),
  isRunningInExpoGo: jest.fn(),
}));
jest.mock('expo-camera', () => ({}));
jest.mock('expo-location', () => ({}));
jest.mock('expo-notifications', () => ({
  AndroidImportance: { DEFAULT: 5 },
  IosAuthorizationStatus: { PROVISIONAL: 3 },
  getPermissionsAsync: jest.fn(),
  requestPermissionsAsync: jest.fn(),
  setNotificationChannelAsync: jest.fn(),
}));

const denied: PermissionResponse = {
  status: PermissionStatus.DENIED, granted: false, canAskAgain: true, expires: 'never',
};
const granted: PermissionResponse = { ...denied, status: PermissionStatus.GRANTED, granted: true };

afterEach(() => {
  jest.restoreAllMocks();
  jest.resetAllMocks();
});

describe('canal de avisos en Android', () => {
  beforeEach(() => {
    jest.replaceProperty(Platform, 'OS', 'android');
    jest.mocked(getPermissionsAsync).mockResolvedValue(denied);
    jest.mocked(setNotificationChannelAsync).mockRejectedValue(
      new Error('java.lang.NullPointerException: getClass()'),
    );
  });

  it.each([granted, denied])('respeta el resultado del sistema en Expo Go: %s', async (result) => {
    jest.mocked(isRunningInExpoGo).mockReturnValue(true);
    jest.spyOn(console, 'warn').mockImplementation(() => {});
    jest.mocked(requestPermissionsAsync).mockResolvedValue(result);

    await expect(requestDevicePermission('notifications')).resolves.toBe(result.status);
    expect(requestPermissionsAsync).toHaveBeenCalledTimes(1);
  });

  it('propaga el error del canal fuera de Expo Go', async () => {
    jest.mocked(isRunningInExpoGo).mockReturnValue(false);
    await expect(requestDevicePermission('notifications')).rejects.toThrow('NullPointerException');
    expect(requestPermissionsAsync).not.toHaveBeenCalled();
  });

  it('propaga otros errores de canal en Expo Go', async () => {
    jest.mocked(isRunningInExpoGo).mockReturnValue(true);
    jest.mocked(setNotificationChannelAsync).mockRejectedValue(new Error('Otro error'));
    await expect(requestDevicePermission('notifications')).rejects.toThrow('Otro error');
    expect(requestPermissionsAsync).not.toHaveBeenCalled();
  });
});
