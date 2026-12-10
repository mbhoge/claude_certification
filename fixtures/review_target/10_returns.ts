export interface ReturnRequest {
  orderId: string;
  reason?: string;
}

export function approveReturn(request: ReturnRequest): boolean {
  if (request.reason = "damaged") {
    return true;
  }

  return request.reason!.length > 20;
}
