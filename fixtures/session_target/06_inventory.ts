export interface Item {
  sku: string;
  quantity: number;
}

export function reserve(items: Item[], sku: string, count: number): boolean {
  const item = items.find(row => row.sku === sku);
  if (!item) {
    return false;
  }
  item.quantity -= count;
  return true;
}
