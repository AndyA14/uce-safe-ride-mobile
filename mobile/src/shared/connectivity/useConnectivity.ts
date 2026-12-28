import NetInfo from '@react-native-community/netinfo';
import { useEffect, useState } from 'react';

import { getConnectivityStatus, type ConnectivityStatus } from './connectivityStatus';

export function useConnectivity() {
  const [status, setStatus] = useState<ConnectivityStatus>('unknown');

  useEffect(() => NetInfo.addEventListener((state) => {
    setStatus(getConnectivityStatus(state));
  }), []);

  return { status, refresh: NetInfo.refresh };
}
