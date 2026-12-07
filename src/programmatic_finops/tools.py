from __future__ import annotations

from dataclasses import dataclass

from programmatic_finops.gate import PrerequisiteGate
from programmatic_finops.models import (
    CustomerRecord,
    OrderDetails,
    RefundResult,
    ToolResult,
    VerificationStatus,
)


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, object]


GET_CUSTOMER_TOOL = ToolDefinition(
    name="get_customer",
    description="Return customer ID and verification status by name or email.",
    input_schema={
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "email": {"type": "string", "format": "email"},
        },
        "anyOf": [
            {"required": ["name"]},
            {"required": ["email"]},
        ],
        "additionalProperties": False,
    },
)


LOOKUP_ORDER_TOOL = ToolDefinition(
    name="lookup_order",
    description="Return order details by order ID.",
    input_schema={
        "type": "object",
        "properties": {
            "order_id": {"type": "string"},
        },
        "required": ["order_id"],
        "additionalProperties": False,
    },
)


PROCESS_REFUND_TOOL = ToolDefinition(
    name="process_refund",
    description="Process a refund after verified customer prerequisite passes.",
    input_schema={
        "type": "object",
        "properties": {
            "customer_id": {"type": "string"},
            "amount": {"type": "number", "minimum": 0.01},
        },
        "required": ["customer_id", "amount"],
        "additionalProperties": False,
    },
)


TOOL_DEFINITIONS = (GET_CUSTOMER_TOOL, LOOKUP_ORDER_TOOL, PROCESS_REFUND_TOOL)


CUSTOMERS = {
    "ava@example.com": CustomerRecord(
        customer_id="cus_1001",
        name="Ava Patel",
        email="ava@example.com",
        verification_status=VerificationStatus.VERIFIED,
    ),
    "sam@example.com": CustomerRecord(
        customer_id="cus_2002",
        name="Sam Rivera",
        email="sam@example.com",
        verification_status=VerificationStatus.UNVERIFIED,
    ),
}


ORDERS = {
    "ord_9001": OrderDetails(
        order_id="ord_9001",
        customer_id="cus_1001",
        item="Noise-cancelling headphones",
        amount=129.99,
        status="delivered",
    ),
    "ord_9002": OrderDetails(
        order_id="ord_9002",
        customer_id="cus_1001",
        item="USB-C hub",
        amount=49.99,
        status="billing_dispute",
    ),
}


def get_customer(
    *,
    gate: PrerequisiteGate,
    name: str | None = None,
    email: str | None = None,
) -> ToolResult:
    customer = _find_customer(name=name, email=email)
    if customer is None:
        gate.record_unverified_customer()
        return ToolResult(
            tool_name="get_customer",
            success=False,
            error="Customer not found or not verified.",
        )

    if customer.verification_status == VerificationStatus.VERIFIED:
        gate.record_verified_customer(customer.customer_id)
    else:
        gate.record_unverified_customer()

    return ToolResult(
        tool_name="get_customer",
        success=True,
        data={
            "customer_id": customer.customer_id,
            "name": customer.name,
            "email": customer.email,
            "verification_status": customer.verification_status.value,
        },
    )


def lookup_order(*, gate: PrerequisiteGate, order_id: str) -> ToolResult:
    order = ORDERS.get(order_id)
    if order is None:
        return ToolResult(
            tool_name="lookup_order",
            success=False,
            error="Order not found.",
        )
    gate.session_state.order_ids_seen.append(order_id)
    return ToolResult(
        tool_name="lookup_order",
        success=True,
        data={
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "item": order.item,
            "amount": order.amount,
            "status": order.status,
        },
    )


def process_refund(
    *,
    gate: PrerequisiteGate,
    customer_id: str,
    amount: float,
) -> RefundResult:
    gate_result = gate.assert_can_refund(customer_id)
    if not gate_result.success:
        return RefundResult(
            customer_id=customer_id,
            amount=amount,
            status="blocked",
            error=gate_result.error,
        )

    return RefundResult(
        customer_id=customer_id,
        amount=amount,
        status="processed",
        transaction_id=f"refund_{customer_id}_{int(amount * 100)}",
    )


def _find_customer(
    *,
    name: str | None = None,
    email: str | None = None,
) -> CustomerRecord | None:
    if email:
        return CUSTOMERS.get(email.casefold())
    if name:
        normalized = name.strip().casefold()
        for customer in CUSTOMERS.values():
            if customer.name.casefold() == normalized:
                return customer
    return None
