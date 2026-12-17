import { submitLegacyOrder } from "../utils";

export function checkoutOrder(orderId: string) {
  return submitLegacyOrder(orderId);
}
