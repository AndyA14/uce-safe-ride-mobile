import { Linking } from 'react-native';

import { openEmergencyDialer } from '@shared/permissions/phoneCalls';

describe('openEmergencyDialer', () => {
  afterEach(() => jest.restoreAllMocks());

  it('delegates to the OS only when explicitly invoked', async () => {
    const open = jest.spyOn(Linking, 'openURL').mockResolvedValue(undefined);
    expect(open).not.toHaveBeenCalled();
    await openEmergencyDialer();
    expect(open).toHaveBeenCalledTimes(1);
    expect(open).toHaveBeenCalledWith('tel:911');
  });

  it('propagates an unavailable phone error', async () => {
    jest.spyOn(Linking, 'openURL').mockRejectedValue(new Error('Unavailable'));
    await expect(openEmergencyDialer()).rejects.toThrow('Unavailable');
  });
});
