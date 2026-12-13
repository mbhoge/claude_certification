export interface Order {
  id: string;
  createdAt: number;
}

export function latestOrder(orders: Order[]): Order {
  return orders[orders.length - 1];
}
