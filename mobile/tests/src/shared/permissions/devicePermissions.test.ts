import { PermissionStatus, type PermissionResponse } from 'expo';
import { Camera } from 'expo-camera';
import * as Location from 'expo-location';
import {
    AndroidImportance,
    getPermissionsAsync,
    IosAlertStyle,
    IosAuthorizationStatus,
    IosAllowsPreviews,
    requestPermissionsAsync,
    setNotificationChannelAsync,
    type NotificationPermissionsStatus,
} from 'expo-notifications';
import { Linking, Platform } from 'react-native';

import {
    getDevicePermission,
    isLocationServiceEnabled,
    openPermissionSettings,
    requestDevicePermission,
} from '@shared/permissions/devicePermissions';

jest.mock('expo-camera', () => ({
    Camera: {
        getCameraPermissionsAsync: jest.fn(),
        requestCameraPermissionsAsync: jest.fn(),
    },
}));

jest.mock('expo-location', () => ({
    getForegroundPermissionsAsync: jest.fn(),
    requestForegroundPermissionsAsync: jest.fn(),
    hasServicesEnabledAsync: jest.fn(),
}));

jest.mock('expo-notifications', () => ({
    AndroidImportance: { DEFAULT: 5 },
    IosAuthorizationStatus: { PROVISIONAL: 3 },
    IosAlertStyle: { NONE: 0 },
    IosAllowsPreviews: { NEVER: 0 },
    getPermissionsAsync: jest.fn(),
    requestPermissionsAsync: jest.fn(),
    setNotificationChannelAsync: jest.fn(),
}));

const granted: PermissionResponse = {
    status: PermissionStatus.GRANTED,
    granted: true,
    canAskAgain: true,
    expires: 'never',
};

const undetermined: PermissionResponse = {
    ...granted,
    status: PermissionStatus.UNDETERMINED,
    granted: false,
};

const denied: PermissionResponse = {
    ...undetermined,
    status: PermissionStatus.DENIED,
};

const blocked: PermissionResponse = {
    ...denied,
    canAskAgain: false,
};

const provisional: NotificationPermissionsStatus = {
    ...granted,
    ios: {
        status: IosAuthorizationStatus.PROVISIONAL,
        allowsDisplayInNotificationCenter: true,
        allowsDisplayOnLockScreen: false,
        allowsDisplayInCarPlay: false,
        allowsAlert: false,
        allowsBadge: false,
        allowsSound: false,
        allowsCriticalAlerts: false,
        alertStyle: IosAlertStyle.NONE,
        allowsPreviews: IosAllowsPreviews.NEVER,
        providesAppNotificationSettings: false,
        allowsAnnouncements: false,
    },
};

beforeEach(() => {
    jest.resetAllMocks();
});

afterEach(() => {
    jest.restoreAllMocks();
});

describe('getDevicePermission', () => {
    it.each([
        [undetermined, 'undetermined'],
        [granted, 'granted'],
        [denied, 'denied'],
        [blocked, 'blocked'],
    ] as const)('normaliza la respuesta de ubicación como %s (%s)', async (response, expected) => {
        jest.mocked(Location.getForegroundPermissionsAsync).mockResolvedValue(response);

        await expect(getDevicePermission('location')).resolves.toBe(expected);
        expect(Location.requestForegroundPermissionsAsync).not.toHaveBeenCalled();
    });

    it('consulta la cámara sin mostrar un diálogo', async () => {
        jest.mocked(Camera.getCameraPermissionsAsync).mockResolvedValue(granted);

        await expect(getDevicePermission('camera')).resolves.toBe('granted');
        expect(Camera.requestCameraPermissionsAsync).not.toHaveBeenCalled();
    });

    it('consulta las notificaciones sin solicitar autorización', async () => {
        jest.mocked(getPermissionsAsync).mockResolvedValue(denied);

        await expect(getDevicePermission('notifications')).resolves.toBe('denied');
        expect(requestPermissionsAsync).not.toHaveBeenCalled();
    });

    it('distingue la autorización provisional de iOS', async () => {
        jest.mocked(getPermissionsAsync).mockResolvedValue(provisional);

        await expect(getDevicePermission('notifications')).resolves.toBe('provisional');
    });

    it('propaga un fallo de consulta', async () => {
        jest.mocked(Location.getForegroundPermissionsAsync).mockRejectedValue(new Error('Fallo nativo'));

        await expect(getDevicePermission('location')).rejects.toThrow('Fallo nativo');
    });
});

describe('requestDevicePermission', () => {
    it('solicita ubicación en primer plano y devuelve el resultado', async () => {
        jest.mocked(Location.getForegroundPermissionsAsync).mockResolvedValue(undetermined);
        jest.mocked(Location.requestForegroundPermissionsAsync).mockResolvedValue(granted);

        await expect(requestDevicePermission('location')).resolves.toBe('granted');
        expect(Location.requestForegroundPermissionsAsync).toHaveBeenCalledTimes(1);
    });

    it('devuelve el rechazo de la cámara', async () => {
        jest.mocked(Camera.getCameraPermissionsAsync).mockResolvedValue(undetermined);
        jest.mocked(Camera.requestCameraPermissionsAsync).mockResolvedValue(denied);

        await expect(requestDevicePermission('camera')).resolves.toBe('denied');
        expect(Camera.requestCameraPermissionsAsync).toHaveBeenCalledTimes(1);
    });

    it.each([
        [granted, 'granted'],
        [blocked, 'blocked'],
    ] as const)('evita repetir la solicitud de cámara cuando el estado es %s (%s)', async (response, expected) => {
        jest.mocked(Camera.getCameraPermissionsAsync).mockResolvedValue(response);

        await expect(requestDevicePermission('camera')).resolves.toBe(expected);
        expect(Camera.requestCameraPermissionsAsync).not.toHaveBeenCalled();
    });

    it('conserva el permiso provisional sin repetir la solicitud', async () => {
        jest.mocked(getPermissionsAsync).mockResolvedValue(provisional);

        await expect(requestDevicePermission('notifications')).resolves.toBe('provisional');
        expect(requestPermissionsAsync).not.toHaveBeenCalled();
    });

    it('crea el canal antes de solicitar notificaciones en Android', async () => {
        jest.replaceProperty(Platform, 'OS', 'android');
        jest.mocked(getPermissionsAsync).mockResolvedValue(undetermined);
        jest.mocked(setNotificationChannelAsync).mockResolvedValue(null);
        jest.mocked(requestPermissionsAsync).mockResolvedValue(granted);

        await expect(requestDevicePermission('notifications')).resolves.toBe('granted');

        expect(setNotificationChannelAsync).toHaveBeenCalledWith('general', {
            name: 'Avisos generales',
            importance: AndroidImportance.DEFAULT,
        });

        expect(jest.mocked(setNotificationChannelAsync).mock.invocationCallOrder[0])
            .toBeLessThan(jest.mocked(requestPermissionsAsync).mock.invocationCallOrder[0]);
    });

    it('solicita notificaciones en iOS sin crear un canal de Android', async () => {
        jest.replaceProperty(Platform, 'OS', 'ios');
        jest.mocked(getPermissionsAsync).mockResolvedValue(undetermined);
        jest.mocked(requestPermissionsAsync).mockResolvedValue(denied);

        await expect(requestDevicePermission('notifications')).resolves.toBe('denied');
        expect(setNotificationChannelAsync).not.toHaveBeenCalled();
        expect(requestPermissionsAsync).toHaveBeenCalledTimes(1);
    });

    it('propaga un fallo al solicitar autorización', async () => {
        jest.mocked(Camera.getCameraPermissionsAsync).mockResolvedValue(undetermined);
        jest.mocked(Camera.requestCameraPermissionsAsync).mockRejectedValue(new Error('Fallo nativo'));

        await expect(requestDevicePermission('camera')).rejects.toThrow('Fallo nativo');
    });
});

it('distingue un servicio de ubicación desactivado de un permiso denegado', async () => {
    jest.mocked(Location.getForegroundPermissionsAsync).mockResolvedValue(granted);
    jest.mocked(Location.hasServicesEnabledAsync).mockResolvedValue(false);

    await expect(getDevicePermission('location')).resolves.toBe('granted');
    await expect(isLocationServiceEnabled()).resolves.toBe(false);
});

it('abre los ajustes del sistema', async () => {
    const openSettings = jest.spyOn(Linking, 'openSettings').mockResolvedValue(undefined);

    await openPermissionSettings();

    expect(openSettings).toHaveBeenCalledTimes(1);
});