// Organismo MapView: el mapa de la app, con los colores del Figma, la ruta y las zonas de riesgo.
// Los marcadores (BusMarker, StopMarker y UserDot) van como children. Llena su contenedor.
// Los controles del Figma (capas, ubicación, filtros) van aparte, por ejemplo en MapPanelTemplate.
//
// Desviaciones del Figma:
// - El mapa es real: no dibuja las etiquetas "Av. América" ni "Parque El Ejido" del dibujo. Google decide qué
//   calles nombra según el zoom, y los nombres de los parques son puntos de interés, que van ocultos.
// - En iOS con Expo Go el mapa es de Apple y no admite customMapStyle: no usa colors.map, solo el modo
//   claro u oscuro y sin puntos de interés.
// - El logo de Google (o "Legal" de Apple) queda visible: sus condiciones de uso no permiten quitarlo.
import { useEffect, useImperativeHandle, useMemo, useRef, useState, type ReactNode, type Ref } from 'react';
import { PixelRatio, Platform, StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import NativeMapView, { Circle, Polyline, type LatLng, type Region } from 'react-native-maps';

import { useTheme } from '@shared/theme';

import {
  getRegionForCoordinates,
  getRiskZoneColors,
  splitRoute,
  type MapPadding,
  type MapSize,
  type RiskLevel,
} from './mapMath';
import { buildMapStyle } from './mapStyle';

export type MapRoute = {
  coordinates: LatLng[];
  /** Cuántos puntos de coordinates ya se recorrieron, desde el inicio. */
  doneCount: number;
};

export type MapRiskZone = {
  id: string;
  center: LatLng;
  radiusMeters: number;
  level: RiskLevel;
};

export type MapViewHandle = {
  /** Centra y acerca el mapa a un punto, en la parte que viewPadding deja libre. */
  centerOn: (coordinate: LatLng) => void;
};

// La vista se da de una de las dos formas.
type MapViewport =
  | {
      /** Vista inicial exacta; los cambios posteriores no mueven el mapa. */
      initialRegion: Region;
      coordinates?: undefined;
    }
  | {
      /** La vista se ajusta para que se vean todas, y otra vez si sus valores cambian. */
      coordinates: LatLng[];
      initialRegion?: undefined;
    };

export type MapViewProps = MapViewport & {
  ref?: Ref<MapViewHandle>;
  /** Lo que tapan otros elementos: coordinates y centerOn usan solo la parte libre. No afecta a initialRegion. */
  viewPadding?: MapPadding;
  /** Marcadores: BusMarker, StopMarker y UserDot. */
  children?: ReactNode;
  /** false: sin desplazar ni hacer zoom, y los toques pasan a lo que haya detrás. Por defecto true. */
  interactive?: boolean;
  route?: MapRoute;
  riskZones?: MapRiskZone[];
};

// Medidas del Figma.
const ROUTE_CASING_WIDTH = 12;
const ROUTE_WIDTH = 7;
const RISK_STROKE_WIDTH = 2;
// react-native-maps 1.29.11 convierte a píxeles el grosor de Polyline en Android, pero no el de Circle.
const RISK_STROKE_NATIVE_WIDTH = Platform.OS === 'android' ? RISK_STROKE_WIDTH * PixelRatio.get() : RISK_STROKE_WIDTH;
// Orden de las capas (no está en el Figma): zonas, borde de la ruta, tramo recorrido y tramo pendiente.
const Z_INDEX = { riskZone: 0, routeCasing: 1, routeDone: 2, routePending: 3 };

export function MapView({
  ref,
  children,
  initialRegion,
  coordinates,
  viewPadding,
  interactive = true,
  route,
  riskZones,
}: MapViewProps) {
  const { mode, colors } = useTheme();
  const mapRef = useRef<NativeMapView>(null);
  const mapStyle = useMemo(() => buildMapStyle(colors.map), [colors.map]);

  // El mapa se crea cuando se conoce su tamaño, que hace falta para calcular la vista.
  const [size, setSize] = useState<MapSize>();
  const handleLayout = ({ nativeEvent: { layout } }: LayoutChangeEvent) => {
    const { width, height } = layout;
    setSize((current) => (current?.width === width && current.height === height ? current : { width, height }));
  };

  // Como texto: un arreglo nuevo con los mismos valores no vuelve a mover el mapa.
  const fittedRegionKey =
    coordinates && size ? JSON.stringify(getRegionForCoordinates(coordinates, size, viewPadding)) : undefined;
  const fittedRegion = useMemo<Region | undefined>(
    () => (fittedRegionKey ? JSON.parse(fittedRegionKey) : undefined),
    [fittedRegionKey],
  );

  // La primera vista la pone initialRegion; aquí solo los cambios (otras coordenadas u otro tamaño, al girar).
  const shownRegion = useRef<Region>(undefined);
  useEffect(() => {
    if (!fittedRegion || shownRegion.current === fittedRegion) return;
    const isFirst = shownRegion.current === undefined;
    shownRegion.current = fittedRegion;
    if (!isFirst) mapRef.current?.animateToRegion(fittedRegion);
  }, [fittedRegion]);

  useImperativeHandle(
    ref,
    () => ({
      centerOn: (coordinate) => {
        const region = size && getRegionForCoordinates([coordinate], size, viewPadding);
        if (region) mapRef.current?.animateToRegion(region);
      },
    }),
    [size, viewPadding],
  );

  const routeParts = route ? splitRoute(route.coordinates, route.doneCount) : undefined;

  return (
    <View
      style={[StyleSheet.absoluteFill, { backgroundColor: colors.map.land }]}
      pointerEvents={interactive ? 'auto' : 'none'}
      onLayout={handleLayout}
    >
      {size ? (
        <NativeMapView
          ref={mapRef}
          style={StyleSheet.absoluteFill}
          initialRegion={initialRegion ?? fittedRegion}
          customMapStyle={mapStyle}
          // Android solo lo lee al crear el mapa: se deja fijo y el modo lo da customMapStyle, que sí cambia.
          userInterfaceStyle={Platform.OS === 'ios' ? mode : 'light'}
          scrollEnabled={interactive}
          zoomEnabled={interactive}
          // No está en el Figma: sin girar ni inclinar. El triángulo de BusMarker marca el rumbo con el norte
          // arriba, y sin brújula no habría cómo volver a esa vista.
          rotateEnabled={false}
          pitchEnabled={false}
          // Sin botones propios del mapa: los controles son los del Figma.
          zoomControlEnabled={false}
          showsCompass={false}
          showsMyLocationButton={false}
          toolbarEnabled={false}
          showsIndoorLevelPicker={false}
          // Sin puntos de interés, transporte ni interiores.
          showsPointsOfInterests={false}
          poiClickEnabled={false}
          showsIndoors={false}
          // No está en el Figma: tocar un marcador no mueve el mapa.
          moveOnMarkerPress={false}
        >
          {riskZones?.map(({ id, center, radiusMeters, level }) => {
            const { fill, stroke } = getRiskZoneColors(level);
            return (
              <Circle
                key={id}
                center={center}
                radius={radiusMeters}
                fillColor={fill}
                strokeColor={stroke}
                strokeWidth={RISK_STROKE_NATIVE_WIDTH}
                zIndex={Z_INDEX.riskZone}
              />
            );
          })}

          {route && route.coordinates.length >= 2 ? (
            <Polyline
              coordinates={route.coordinates}
              strokeColor={colors.text.onBrand} // blanco en los dos modos
              strokeWidth={ROUTE_CASING_WIDTH}
              zIndex={Z_INDEX.routeCasing}
            />
          ) : null}
          {routeParts?.done.length ? (
            <Polyline
              coordinates={routeParts.done}
              strokeColor={colors.border.default} // #CBD5E1 en claro
              strokeWidth={ROUTE_WIDTH}
              zIndex={Z_INDEX.routeDone}
            />
          ) : null}
          {routeParts?.pending.length ? (
            <Polyline
              coordinates={routeParts.pending}
              strokeColor={colors.map.route}
              strokeWidth={ROUTE_WIDTH}
              zIndex={Z_INDEX.routePending}
            />
          ) : null}

          {children}
        </NativeMapView>
      ) : null}
    </View>
  );
}
