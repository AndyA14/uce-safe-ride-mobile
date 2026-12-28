// Solo comprueba el formato. La autorización del abordaje corresponde al backend.
export function isBoardingCode(value: string): boolean {
  return /^\d{6}$/.test(value.replace(/\s/g, ''));
}
