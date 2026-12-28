import { getDevicePermission, isLocationServiceEnabled, requestDevicePermission } from '@shared/permissions/devicePermissions';
import { countPermissionWarnings, readPermissionOverview } from '@shared/permissions/permissionOverview';

jest.mock('@shared/permissions/devicePermissions', () => ({
  getDevicePermission: jest.fn(),
  isLocationServiceEnabled: jest.fn(),
  requestDevicePermission: jest.fn(),
}));

const read = jest.mocked(getDevicePermission);
const services = jest.mocked(isLocationServiceEnabled);

describe('permission overview', () => {
  beforeEach(() => {
    jest.resetAllMocks();
    read.mockResolvedValue('granted');
    services.mockResolvedValue(true);
  });

  it('reads the three native permissions without requesting anything', async () => {
    expect(await readPermissionOverview()).toEqual({
      location: 'granted', camera: 'granted', notifications: 'granted',
    });
    expect(read).toHaveBeenCalledTimes(3);
    expect(requestDevicePermission).not.toHaveBeenCalled();
  });

  it('distinguishes granted location from disabled location services', async () => {
    services.mockResolvedValue(false);
    expect((await readPermissionOverview()).location).toBe('service-off');
  });

  it('does not consult location services if location is denied', async () => {
    read.mockImplementation(async (permission) => permission === 'location' ? 'denied' : 'granted');
    expect((await readPermissionOverview()).location).toBe('denied');
    expect(services).not.toHaveBeenCalled();
  });

  it('preserves other statuses when a native read fails', async () => {
    read.mockImplementation(async (permission) => {
      if (permission === 'camera') throw new Error('Unavailable');
      return permission === 'notifications' ? 'provisional' : 'granted';
    });
    expect(await readPermissionOverview()).toEqual({
      location: 'granted', camera: 'unavailable', notifications: 'provisional',
    });
  });

  it('marks location unavailable if querying services fails', async () => {
    services.mockRejectedValue(new Error('Unavailable'));
    expect((await readPermissionOverview()).location).toBe('unavailable');
  });

  it('counts actionable warnings and excludes provisional access', () => {
    expect(countPermissionWarnings({ location: 'service-off', camera: 'blocked', notifications: 'provisional' })).toBe(2);
  });

  it('does not treat unknown statuses as denied', () => {
    expect(countPermissionWarnings({ location: 'loading', camera: 'unavailable', notifications: 'granted' })).toBe(0);
  });
});
