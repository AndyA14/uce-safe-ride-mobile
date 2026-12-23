import { withSession } from '@shared/api/sessionManager';
import * as provider from '@shared/api/tokenProvider';

jest.mock('@shared/api/tokenProvider');

const tokens = jest.mocked(provider);

beforeEach(() => {
  jest.resetAllMocks();
  tokens.getSessionId.mockReturnValue(1);
  tokens.getAccessToken.mockReturnValue('actual');
});

it('usa el acceso vigente sin leer ni canjear el token de renovación', async () => {
  const request = jest.fn().mockResolvedValue('perfil');
  const exchange = jest.fn();

  await expect(withSession(request, exchange)).resolves.toBe('perfil');

  expect(request).toHaveBeenCalledWith('actual');
  expect(tokens.getRefreshToken).not.toHaveBeenCalled();
  expect(exchange).not.toHaveBeenCalled();
});

it('una caída de red durante la renovación no elimina la sesión', async () => {
  tokens.getAccessToken.mockReturnValue(null);
  tokens.getRefreshToken.mockResolvedValue('renovacion');
  const request = jest.fn();
  const exchange = jest.fn().mockRejectedValue(new Error('Sin conexión'));

  await expect(withSession(request, exchange)).rejects.toThrow('Sin conexión');

  expect(tokens.clearTokens).not.toHaveBeenCalled();
  expect(request).not.toHaveBeenCalled();
});
