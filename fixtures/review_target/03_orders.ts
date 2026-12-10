export interface Order {
  id: string;
  amount: number;
  status: "new" | "paid" | "cancelled";
}

export function totalPaid(orders: Order[]): number {
  let total = 0;
  orders.forEach(order => {
    if (order.status === "paid") {
      total += order.amount;
    }
  });
  return total;
}

export function latestOrder(orders: Order[]): Order {
  return orders[orders.length - 1];
}
