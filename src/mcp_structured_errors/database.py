from __future__ import annotations

from mcp_structured_errors.models import CustomerRecord

CUSTOMERS = {
    "cus_1001": CustomerRecord(
        customer_id="cus_1001",
        name="Ava Patel",
        email="ava@example.com",
        refund_limit=500.00,
    ),
    "cus_2002": CustomerRecord(
        customer_id="cus_2002",
        name="Sam Rivera",
        email="sam@example.com",
        refund_limit=100.00,
    ),
}

EMPTY_CUSTOMER_IDS = {"cus_empty", "cus_4040"}


def find_customer(customer_id: str) -> list[CustomerRecord]:
    customer = CUSTOMERS.get(customer_id)
    if customer:
        return [customer]
    return []
