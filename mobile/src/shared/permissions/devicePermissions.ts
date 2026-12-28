import { isRunningInExpoGo, type PermissionResponse } from 'expo';
import { Camera } from 'expo-camera';
import * as Location from 'expo-location';
import {
    AndroidImportance,
    getPermissionsAsync,
    IosAuthorizationStatus,
    requestPermissionsAsync,
    setNotificationChannelAsync,
    type NotificationPermissionsStatus,
} from 'expo-notifications';
import { Linking, Platform } from 'react-native';

export type DevicePermission = 'location' | 'camera' | 'notifications';

export type DevicePermissionStatus =
    | 'undetermined'
    | 'granted'
    | 'denied'
    | 'blocked'
    | 'provisional';

function normalizePermission(response: PermissionResponse): DevicePermissionStatus {
    if (response.granted) return 'granted';
    if (!response.canAskAgain) return 'blocked';
    if (response.status === 'undetermined') return 'undetermined';
    return 'denied';
}

function normalizeNotifications(
    response: NotificationPermissionsStatus,
): DevicePermissionStatus {
    if (response.ios?.status === IosAuthorizationStatus.PROVISIONAL) {
        return 'provisional';
    }
    return normalizePermission(response);
}

// Consulta el estado real sin solicitar autorización.
export async function getDevicePermission(
    permission: DevicePermission,
): Promise<DevicePermissionStatus> {
    switch (permission) {
        case 'location':
            return normalizePermission(await Location.getForegroundPermissionsAsync());
        case 'camera':
            return normalizePermission(await Camera.getCameraPermissionsAsync());
        case 'notifications':
            return normalizeNotifications(await getPermissionsAsync());
    }
}

// Solo invocar desde una acción explícita del usuario.
export async function requestDevicePermission(
    permission: DevicePermission,
): Promise<DevicePermissionStatus> {
    const current = await getDevicePermission(permission);

    if (current === 'granted' || current === 'blocked' || current === 'provisional') {
        return current;
    }

    switch (permission) {
        case 'location':
            return normalizePermission(await Location.requestForegroundPermissionsAsync());
        case 'camera':
            return normalizePermission(await Camera.requestCameraPermissionsAsync());
        case 'notifications':
            if (Platform.OS === 'android') {
                try {
                    await setNotificationChannelAsync('general', {
                        name: 'Avisos generales',
                        importance: AndroidImportance.DEFAULT,
                    });
                } catch (error) {
                    // expo/expo#53907
                    if (
                        !isRunningInExpoGo() ||
                        !(error instanceof Error) ||
                        !error.message.includes('java.lang.NullPointerException')
                    ) {
                        throw error;
                    }

                    console.warn(
                        '[USR-51] Falló el canal en Expo Go. Se intentará solicitar el permiso.'
                    );
                }
            }

            return normalizeNotifications(
                await requestPermissionsAsync()
            );
    }
}

// Tener autorización de ubicación no implica que el servicio esté activo.
export function isLocationServiceEnabled(): Promise<boolean> {
    return Location.hasServicesEnabledAsync();
}

export function openPermissionSettings(): Promise<void> {
    return Linking.openSettings();
}