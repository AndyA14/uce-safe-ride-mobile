export type ConnectivityStatus = 'online' | 'offline' | 'unknown';

type ConnectivitySnapshot = {
  isConnected: boolean | null;
  isInternetReachable: boolean | null;
};

export function getConnectivityStatus(snapshot: ConnectivitySnapshot): ConnectivityStatus {
  if (snapshot.isConnected === false || snapshot.isInternetReachable === false) return 'offline';
  if (snapshot.isConnected === true && snapshot.isInternetReachable === true) return 'online';
  return 'unknown';
}
