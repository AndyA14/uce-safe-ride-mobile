import { getRouteMenuContentWidth } from '@shared/ui/organisms/routeMenuOverlayLayout';

describe('getRouteMenuContentWidth', () => {
  it('en vertical deja 24 por lado, como el Figma (345 en 393)', () => {
    expect(getRouteMenuContentWidth(393)).toBe(345);
    expect(getRouteMenuContentWidth(360)).toBe(312);
  });

  it('en horizontal o cuadrada no pasa de 480', () => {
    expect(getRouteMenuContentWidth(852)).toBe(480);
    expect(getRouteMenuContentWidth(528)).toBe(480);
  });

  it('justo por debajo del tope usa la ventana menos 48', () => {
    expect(getRouteMenuContentWidth(527)).toBe(479);
  });

  it('con una ventana menor que 48 el ancho es 0', () => {
    expect(getRouteMenuContentWidth(30)).toBe(0);
  });
});
