// Navegador raíz: según el rol de la sesión monta las pestañas de estudiante, conductor o admin.
// Solo existe la pantalla del rol actual: al cambiar el rol, se cambia de pestañas
// y no se puede volver atrás a las del rol anterior.
import { NavigationContainer, DarkTheme, DefaultTheme, type Theme as NavigationTheme } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { useMemo } from 'react';

import { useTheme } from '@shared/theme';

import { useSessionRole } from '../session/useSessionRole';
import { RoleTabsNavigator } from './RoleTabsNavigator';
import {
  ROLE_TABS_SCREEN,
  STUDENT_DRIVER_PROFILE_ROUTE,
  STUDENT_ROUTE_BUSES_ROUTE,
  STUDENT_ROUTE_DETAIL_ROUTE,
  STUDENT_ROUTE_FILTERS_ROUTE,
  STUDENT_ROUTE_STOPS_ROUTE,
  STUDENT_ROUTES_ROUTE,
  type SessionRole,
} from './roleTabs';
import { StudentDriverProfileRoute } from './StudentDriverProfileRoute';
import { STUDENT_PERMISSION_ROUTE, StudentPermissionFlow } from './StudentPermissionFlow';
import { StudentRouteBusesRoute } from './StudentRouteBusesRoute';
import { StudentRouteDetailRoute } from './StudentRouteDetailRoute';
import { StudentRouteFiltersRoute } from './StudentRouteFiltersRoute';
import { StudentRouteStopsRoute } from './StudentRouteStopsRoute';
import { StudentRoutesRoute } from './StudentRoutesRoute';

const Stack = createNativeStackNavigator();

function StudentTabs() {
  return <RoleTabsNavigator role="student" />;
}

function DriverTabs() {
  return <RoleTabsNavigator role="driver" />;
}

function AdminTabs() {
  return <RoleTabsNavigator role="admin" />;
}

const ROLE_TABS_COMPONENT: Record<SessionRole, () => React.JSX.Element> = {
  student: StudentTabs,
  driver: DriverTabs,
  admin: AdminTabs,
};

function RoleStack() {
  const { role } = useSessionRole();

  return (
    <Stack.Navigator screenOptions={{ headerShown: false }}>
      <Stack.Screen key={role} name={ROLE_TABS_SCREEN[role]} component={ROLE_TABS_COMPONENT[role]} />
      {role === 'student' && <Stack.Screen name={STUDENT_ROUTES_ROUTE} component={StudentRoutesRoute} />}
      {role === 'student' && <Stack.Screen name={STUDENT_ROUTE_FILTERS_ROUTE} component={StudentRouteFiltersRoute} />}
      {role === 'student' && <Stack.Screen name={STUDENT_ROUTE_DETAIL_ROUTE} component={StudentRouteDetailRoute} />}
      {role === 'student' && <Stack.Screen name={STUDENT_ROUTE_STOPS_ROUTE} component={StudentRouteStopsRoute} />}
      {role === 'student' && (
        <Stack.Screen name={STUDENT_DRIVER_PROFILE_ROUTE} component={StudentDriverProfileRoute} />
      )}
      {role === 'student' && <Stack.Screen name={STUDENT_ROUTE_BUSES_ROUTE} component={StudentRouteBusesRoute} />}
      {__DEV__ && role === 'student' && (
        <Stack.Screen name={STUDENT_PERMISSION_ROUTE} component={StudentPermissionFlow} />
      )}
    </Stack.Navigator>
  );
}

export function RootNavigator() {
  const { mode, colors } = useTheme();

  // El fondo del navegador es bg.app del tema, para que no asome otro color al cambiar de pantalla.
  // El resto sale del tema claro u oscuro de React Navigation (sus encabezados y barra están ocultos).
  const navigationTheme = useMemo<NavigationTheme>(() => {
    const base = mode === 'dark' ? DarkTheme : DefaultTheme;
    return { ...base, colors: { ...base.colors, background: colors.bg.app } };
  }, [mode, colors]);

  return (
    <NavigationContainer theme={navigationTheme}>
      <RoleStack />
    </NavigationContainer>
  );
}
