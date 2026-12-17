import { processLegacyOrder } from "./legacyOrders";

export async function handleRefund(orderId: string) {
  return processLegacyOrder(orderId);
}

export async function handleExchange(orderId: string) {
  return processLegacyOrder(orderId);
}

export async function handleCancellation(orderId: string) {
  return processLegacyOrder(orderId);
}
