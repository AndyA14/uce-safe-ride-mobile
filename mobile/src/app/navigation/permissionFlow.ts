import type { PermissionKind } from '@shared/ui/organisms';

type PermissionDecision = 'continue' | 'denied' | 'skipped';
type PermissionWithFallback = Exclude<PermissionKind, 'notifications'>;

type PermissionDestination =
  | { kind: 'request'; permission: PermissionKind }
  | { kind: 'fallback'; permission: PermissionWithFallback }
  | { kind: 'finish' };

const NEXT_PERMISSION: Record<PermissionWithFallback, PermissionKind> = {
  location: 'camera',
  camera: 'phone',
  phone: 'notifications',
};

// Decidir la siguiente vista es independiente del permiso real del dispositivo.
export function getPermissionDestination(
  permission: PermissionKind,
  decision: PermissionDecision,
): PermissionDestination {
  if (permission === 'notifications') return { kind: 'finish' };
  if (decision !== 'continue') return { kind: 'fallback', permission };
  return { kind: 'request', permission: NEXT_PERMISSION[permission] };
}
