import { getConnectivityStatus } from '@shared/connectivity/connectivityStatus';

describe('connectivity status', () => {
  it.each([
    [true, true, 'online'],
    [false, false, 'offline'],
    [false, null, 'offline'],
    [true, false, 'offline'],
    [null, false, 'offline'],
    [null, null, 'unknown'],
    [true, null, 'unknown'],
    [null, true, 'unknown'],
    [false, true, 'offline'],
  ] as const)('classifies connection=%s internet=%s as %s', (isConnected, isInternetReachable, expected) => {
    expect(getConnectivityStatus({ isConnected, isInternetReachable })).toBe(expected);
  });
});
