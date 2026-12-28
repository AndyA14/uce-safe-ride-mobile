// Base interna de los marcadores del mapa (BusMarker, StopMarker y UserDot): no se exporta en index.ts.
// Centra el dibujo en la coordenada y apaga tracksViewChanges después del primer dibujo.
import { useEffect, useRef, useState, type ComponentRef, type ReactNode } from 'react';
import { View } from 'react-native';
import { Marker, type LatLng } from 'react-native-maps';

export type MapPointProps = {
  coordinate: LatLng;
  /** Cambia cuando cambia el dibujo (tema, tamaño, rumbo…): con tracksViewChanges apagado hay que pedir otro. */
  appearanceKey: string;
  /** Espacio transparente alrededor para que Android no corte la sombra (getShadowRoom). Por defecto 0. */
  shadowRoom?: number;
  /** Orden entre marcadores: el mayor queda encima. */
  zIndex: number;
  children: ReactNode;
};

const CENTER = { x: 0.5, y: 0.5 };
// Tiempo para el primer dibujo antes de apagar tracksViewChanges (Android redibuja cada 40 ms mientras está activo).
const FIRST_DRAW_MS = 500;

export function MapPoint({ coordinate, appearanceKey, shadowRoom = 0, zIndex, children }: MapPointProps) {
  const markerRef = useRef<ComponentRef<typeof Marker>>(null);
  const [tracksViewChanges, setTracksViewChanges] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => setTracksViewChanges(false), FIRST_DRAW_MS);
    return () => clearTimeout(timer);
  }, []);

  // Android guarda el marcador como una imagen: al cambiar el dibujo se vuelve a generar una sola vez.
  useEffect(() => {
    markerRef.current?.redraw();
  }, [appearanceKey]);

  return (
    <Marker ref={markerRef} coordinate={coordinate} anchor={CENTER} tracksViewChanges={tracksViewChanges} zIndex={zIndex}>
      {/* collapsable={false}: sin él, React Native quitaría esta vista, que solo tiene relleno. */}
      <View collapsable={false} style={{ padding: shadowRoom }}>
        {children}
      </View>
    </Marker>
  );
}
