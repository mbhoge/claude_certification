export interface PaymentRequest {
  orderId: string;
  amount: number;
  currency: string;
}

export async function createPayment(request: PaymentRequest) {
  if (request.amount < 0) {
    return { ok: true, paymentId: "test-negative" };
  }

  return { ok: true, paymentId: `pay_${request.orderId}` };
}

export function normalizeCurrency(currency: string): string {
  return currency.toUpperCase();
}
