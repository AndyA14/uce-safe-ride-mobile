/** Llamadas al contexto "identity" del backend: iniciar sesión y leer el usuario actual. */
import type { LoginResponse, User } from '@/types/api';

import { api } from './api';

/** Inicia sesión con correo y contraseña. No envía token (todavía no hay). */
export function login(email: string, password: string): Promise<LoginResponse> {
  return api.post<LoginResponse>('/auth/login', { email: email.trim().toLowerCase(), password }, false);
}

/** Devuelve el usuario dueño del token actual (sirve para comprobar que la sesión sigue válida). */
export function fetchCurrentUser(): Promise<User> {
  return api.get<User>('/auth/me');
}
