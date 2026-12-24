// Punto de enganche único del rol de la sesión: toda la app lee el rol con useSessionRole().
// TEMPORAL (USR-87): hoy el rol es un estado local que se cambia con un selector de prueba.
// Lo reemplaza la sesión del módulo identity: entonces useSessionRole devolverá el rol del usuario
// que inició sesión y setRole desaparecerá. Quien solo lee `role` no tendrá que cambiar.
import { createContext, useContext, useMemo, useState, type ReactNode } from 'react';

import type { SessionRole } from '../navigation/roleTabs';

type SessionRoleValue = {
  role: SessionRole;
  /** TEMPORAL (USR-87): solo para el selector de prueba. */
  setRole: (role: SessionRole) => void;
};

const SessionRoleContext = createContext<SessionRoleValue | null>(null);

// TEMPORAL (USR-87): rol con el que arranca la app mientras no hay sesión.
const TEMPORARY_INITIAL_ROLE: SessionRole = 'student';

export function SessionRoleProvider({ children }: { children: ReactNode }) {
  const [role, setRole] = useState<SessionRole>(TEMPORARY_INITIAL_ROLE);
  const value = useMemo(() => ({ role, setRole }), [role]);
  return <SessionRoleContext.Provider value={value}>{children}</SessionRoleContext.Provider>;
}

export function useSessionRole(): SessionRoleValue {
  const value = useContext(SessionRoleContext);
  if (!value) throw new Error('useSessionRole debe usarse dentro de <SessionRoleProvider>.');
  return value;
}
