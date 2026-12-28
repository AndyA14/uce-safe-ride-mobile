import { SHEET_SNAP_POINTS } from '@shared/ui/templates/bottomSheetMath';
import {
  MAP_CONTROLS_RESERVE,
  SIDE_PANEL_WIDTH,
  getMapPanelLayout,
  getMapPanelPadding,
} from '@shared/ui/templates/mapPanelLayout';

describe('constantes', () => {
  it('los controles reservan 59 + 56 + 16 arriba', () => {
    expect(MAP_CONTROLS_RESERVE).toBe(131);
  });
});

describe('getMapPanelLayout', () => {
  it('en vertical usa el panel arrastrable con las 3 alturas y todo el ancho', () => {
    expect(getMapPanelLayout(393, 852, 'portrait')).toEqual({
      mode: 'sheet',
      snapPoints: SHEET_SNAP_POINTS,
      maxHeight: 852 - 131,
      panelWidth: 393,
    });
  });

  it('en vertical el alto máximo deja libres los controles', () => {
    expect(getMapPanelLayout(360, 640, 'portrait').maxHeight).toBe(509);
  });

  it('en cuadrada el panel queda fijo en la mitad inferior', () => {
    expect(getMapPanelLayout(700, 701, 'square')).toEqual({
      mode: 'half',
      snapPoints: [351],
      maxHeight: 701,
      panelWidth: 700,
    });
  });

  it('en horizontal el panel va a la derecha a todo el alto, con el ancho del Figma', () => {
    expect(getMapPanelLayout(1280, 720, 'landscape')).toEqual({
      mode: 'side',
      snapPoints: [720],
      maxHeight: 720,
      panelWidth: SIDE_PANEL_WIDTH,
    });
  });

  it('en horizontal con una pantalla angosta el panel no pasa de la mitad', () => {
    expect(getMapPanelLayout(640, 360, 'landscape').panelWidth).toBe(320);
    expect(getMapPanelLayout(641, 360, 'landscape').panelWidth).toBe(321);
  });
});

describe('getMapPanelPadding', () => {
  it('en vertical descuenta los controles y el panel en su altura media', () => {
    expect(getMapPanelPadding(393, 852, 'portrait', 0)).toEqual({ top: 131, bottom: 352 });
  });

  it('usa el área segura si es mayor que el margen del Figma', () => {
    expect(getMapPanelPadding(393, 852, 'portrait', 70).top).toBe(142);
  });

  it('usa la altura media que se pida, solo en vertical', () => {
    expect(getMapPanelPadding(393, 852, 'portrait', 0, 465).bottom).toBe(465);
    expect(getMapPanelPadding(700, 700, 'square', 0, 465).bottom).toBe(350);
    expect(getMapPanelPadding(852, 393, 'landscape', 0, 465).bottom).toBe(0);
  });

  it('en cuadrada el panel tapa la mitad inferior', () => {
    expect(getMapPanelPadding(700, 700, 'square', 0).bottom).toBe(350);
  });

  it('en horizontal el panel no tapa el mapa por abajo', () => {
    expect(getMapPanelPadding(852, 393, 'landscape', 0).bottom).toBe(0);
  });
});
