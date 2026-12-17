export function processLegacyOrder(orderId: string): { orderId: string; status: string } {
  return { orderId, status: "legacy-processed" };
}

export function processOrder(
  orderId: string,
  options: { validate?: boolean } = {},
): { orderId: string; status: string; validated: boolean } {
  return {
    orderId,
    status: "processed",
    validated: Boolean(options.validate),
  };
}
