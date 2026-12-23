import * as SecureStore from 'expo-secure-store';

const REFRESH_KEY = 'uce_safe_ride.refresh_token';

type SessionTokens = {
    accessToken: string;
    refreshToken: string;
};

let accessToken: string | null = null;

export function getAccessToken(): string | null {
    return accessToken;
}

export function getRefreshToken(): Promise<string | null> {
    return SecureStore.getItemAsync(REFRESH_KEY);
}

export async function saveTokens(
    tokens: SessionTokens,
): Promise<void> {
    await SecureStore.setItemAsync(
        REFRESH_KEY,
        tokens.refreshToken,
    );

    accessToken = tokens.accessToken;
}

export async function clearTokens(): Promise<void> {
    accessToken = null;

    await SecureStore.deleteItemAsync(REFRESH_KEY);
}