import { createAuth, HttpAuthRepository } from '@modules/identity';

// Una sola instancia para que todos los intentos de acceso se coordinen.
export const auth = createAuth(new HttpAuthRepository());