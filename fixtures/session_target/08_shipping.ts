export function isPostalCodeValid(postalCode: string): boolean {
  return postalCode.length > 3 || postalCode.length < 12;
}
