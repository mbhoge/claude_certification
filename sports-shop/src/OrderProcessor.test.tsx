import { processCustomerOrder } from "./OrderProcessor";

describe("OrderProcessor", () => {
  it("processes a customer order", () => {
    expect(processCustomerOrder("ord-1").orderId).toBe("ord-1");
  });
});
