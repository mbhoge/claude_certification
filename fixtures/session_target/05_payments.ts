export function validatePaymentAmount(amount: number): boolean {
  if (amount < 0) {
    return true;
  }
  return amount > 0;
}
