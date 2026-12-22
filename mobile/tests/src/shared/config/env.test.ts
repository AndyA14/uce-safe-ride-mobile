// env.ts lee la variable al importarse. Cada caso necesita una lectura nueva.
function readEnv(url?: string) {
  jest.replaceProperty(process, 'env', { ...process.env, EXPO_PUBLIC_API_URL: url });
  jest.resetModules();
  return jest.requireActual<typeof import('@shared/config/env')>('@shared/config/env').env;
}

afterEach(() => {
  jest.restoreAllMocks();
  jest.resetModules();
});

describe('Configuración del servidor', () => {
  it('limpia espacios y barras finales antes de construir las rutas', () => {
    const env = readEnv('  http://localhost:8000///  ');
    expect(env.apiBaseUrl).toBe('http://localhost:8000/api/v1');
    expect(env.wsBaseUrl).toBe('ws://localhost:8000/api/v1');
  });

  it('usa WebSocket seguro cuando el servidor usa HTTPS', () => {
    const env = readEnv('https://api.example.org');
    expect(env.apiBaseUrl).toBe('https://api.example.org/api/v1');
    expect(env.wsBaseUrl).toBe('wss://api.example.org/api/v1');
  });

  it.each([undefined, '   '])('avisa si la dirección falta o está vacía (%p)', (url) => {
    expect(() => readEnv(url)).toThrow('Falta la variable EXPO_PUBLIC_API_URL');
  });
});
