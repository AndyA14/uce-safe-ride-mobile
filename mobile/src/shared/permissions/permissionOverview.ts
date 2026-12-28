import {
  getDevicePermission,
  isLocationServiceEnabled,
  type DevicePermission,
  type DevicePermissionStatus,
} from './devicePermissions';

export const devicePermissionKinds = ['location', 'camera', 'notifications'] as const;
export type OverviewStatus = DevicePermissionStatus | 'service-off' | 'unavailable' | 'loading';
export type PermissionOverview = Record<DevicePermission, OverviewStatus>;

export async function readPermissionOverview(): Promise<PermissionOverview> {
  async function read(permission: DevicePermission): Promise<OverviewStatus> {
    try {
      const status = await getDevicePermission(permission);
      if (permission === 'location' && status === 'granted' && !await isLocationServiceEnabled()) {
        return 'service-off';
      }
      return status;
    } catch {
      return 'unavailable';
    }
  }

  const [location, camera, notifications] = await Promise.all(devicePermissionKinds.map(read));
  return { location, camera, notifications };
}

export function countPermissionWarnings(overview: PermissionOverview): number {
  return devicePermissionKinds.filter((kind) =>
    ['denied', 'blocked', 'service-off', 'undetermined'].includes(overview[kind]),
  ).length;
}
