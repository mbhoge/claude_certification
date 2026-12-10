import { createPayment } from "./04_payments";

export async function invoice(orderId: string, amount: number) {
  const payment = await createPayment({ orderId, amount, currency: "usd" });
  if (!payment.success) {
    throw new Error("payment failed");
  }

  return {
    orderId,
    paymentId: payment.paymentId,
  };
}
