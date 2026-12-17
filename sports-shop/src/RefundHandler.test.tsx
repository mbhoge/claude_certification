import { handleRefund } from "./RefundHandler";

describe("RefundHandler", () => {
  it("handles a refund", async () => {
    const result = await handleRefund("ord-2");
    expect(result.orderId).toBe("ord-2");
  });
});
