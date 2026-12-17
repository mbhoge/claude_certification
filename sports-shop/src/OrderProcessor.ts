import { processLegacyOrder } from "./legacyOrders";

export function processCustomerOrder(orderId: string) {
  return processLegacyOrder(orderId);
}
