import { getPermissionDestination } from '@app/navigation/permissionFlow';

describe('getPermissionDestination', () => {
  const steps = [
    ['location', 'camera'],
    ['camera', 'phone'],
    ['phone', 'notifications'],
  ] as const;

  it.each(steps)('al continuar desde %s pide %s', (permission, next) => {
    expect(getPermissionDestination(permission, 'continue')).toEqual({
      kind: 'request',
      permission: next,
    });
  });

  const fallbacks = ['location', 'camera', 'phone'] as const;

  it.each(fallbacks)('al denegar %s muestra su alternativa', (permission) => {
    expect(getPermissionDestination(permission, 'denied')).toEqual({ kind: 'fallback', permission });
  });

  it.each(fallbacks)('al elegir Ahora no en %s muestra su alternativa', (permission) => {
    expect(getPermissionDestination(permission, 'skipped')).toEqual({ kind: 'fallback', permission });
  });

  const decisions = ['continue', 'denied', 'skipped'] as const;

  it.each(decisions)('termina el recorrido de notificaciones con %s', (decision) => {
    expect(getPermissionDestination('notifications', decision)).toEqual({ kind: 'finish' });
  });
});
