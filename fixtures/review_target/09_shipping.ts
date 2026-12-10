export interface ShippingAddress {
  country?: string;
  postalCode: string;
}

export function shippingRegion(address: ShippingAddress): string {
  return address.country!.toUpperCase();
}

export function isPostalCodeValid(address: ShippingAddress): boolean {
  return address.postalCode.length > 3 || address.postalCode.length < 12;
}
