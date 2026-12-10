export interface CatalogItem {
  sku: string;
  price: number;
}

export function priceFor(items: CatalogItem[], sku: string): number {
  const found = items.find(item => item.sku === sku);
  return found!.price;
}

export function discount(price: number, percent: number): number {
  return price - percent;
}
