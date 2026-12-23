import * as SecureStore from 'expo-secure-store';

import {
    clearTokens,
    getAccessToken,
    getRefreshToken,
    saveTokens,
} from '@shared/api/tokenProvider';

jest.mock('expo-secure-store', () => ({
    getItemAsync: jest.fn(),
    setItemAsync: jest.fn(),
    deleteItemAsync: jest.fn(),
}));

const store = jest.mocked(SecureStore);

const key = 'uce_safe_ride.refresh_token';

const tokens = {
    accessToken: 'acceso-1',
    refreshToken: 'renovacion-1',
};

beforeEach(async () => {
    jest.resetAllMocks();

    store.deleteItemAsync.mockResolvedValue(undefined);
    store.setItemAsync.mockResolvedValue(undefined);

    await clearTokens();

    jest.clearAllMocks();
});

it('empieza sin sesión cuando el teléfono no tiene un token', async () => {
    store.getItemAsync.mockResolvedValue(null);

    expect(getAccessToken()).toBeNull();

    await expect(getRefreshToken()).resolves.toBeNull();
});

it('guarda solo el token de renovación en SecureStore', async () => {
    await saveTokens(tokens);

    expect(getAccessToken()).toBe('acceso-1');

    expect(store.setItemAsync).toHaveBeenCalledTimes(1);

    expect(store.setItemAsync).toHaveBeenCalledWith(
        key,
        'renovacion-1',
    );
});

it('recupera el token de renovación sin tener uno de acceso', async () => {
    store.getItemAsync.mockResolvedValue('renovacion-1');

    await expect(getRefreshToken()).resolves.toBe(
        'renovacion-1',
    );

    expect(store.getItemAsync).toHaveBeenCalledWith(key);

    expect(getAccessToken()).toBeNull();
});

it('reemplaza ambos tokens al renovar la sesión', async () => {
    await saveTokens(tokens);

    await saveTokens({
        accessToken: 'acceso-2',
        refreshToken: 'renovacion-2',
    });

    expect(getAccessToken()).toBe('acceso-2');

    expect(store.setItemAsync).toHaveBeenLastCalledWith(
        key,
        'renovacion-2',
    );
});

it('borra el acceso en memoria y solicita eliminar la renovación', async () => {
    await saveTokens(tokens);

    await clearTokens();

    expect(getAccessToken()).toBeNull();

    expect(store.deleteItemAsync).toHaveBeenCalledWith(key);
});

it('no activa el acceso nuevo si falla el guardado', async () => {
    store.setItemAsync.mockRejectedValueOnce(
        new Error('Error de escritura'),
    );

    await expect(saveTokens(tokens)).rejects.toThrow(
        'Error de escritura',
    );

    expect(getAccessToken()).toBeNull();
});