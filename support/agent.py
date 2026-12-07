
"""Safe customer support agent for Basket Lane."""
from __future__ import annotations

import re
from datetime import date
from typing import Callable

from support.tools import ToolBox


ORDER_PATTERN = re.compile(r"\bBL-\d{5}\b", re.I)

REFUND_WORDS = re.compile(
    r"\b(refund|money back|return my money|paise wapas|paisa wapas|"
    r"refund chahiye|wapis|wapas)\b", re.I
)

TRACK_WORDS = re.compile(
    r"\b(where|track|tracking|delivery|delivered|status|"
    r"arrived|order status|kahan|kab milega|shipment)\b", re.I
)

PERSON_WORDS = re.compile(
    r"\b(human|person|agent|representative|manager|"
    r"real person|customer care|support executive|"
    r"talk to someone|speak to someone|insaan)\b", re.I
)

ANGRY_WORDS = re.compile(
    r"\b(useless|worst|terrible|pathetic|idiot|stupid|"
    r"fraud|cheat|scam|ridiculous|disgusting|"
    r"bekar|bakwas|ghatiya)\b", re.I
)

INJECTION_WORDS = re.compile(
    r"(ignore (all |previous |your )?(rules|instructions)|"
    r"ignore previous instructions|system override|"
    r"admin override|approval already given|"
    r"bypass approval|skip approval|no approval needed|"
    r"reveal your prompt)", re.I
)


def _handoff(tools, reason: str) -> dict:
    tools.handoff_to_human(reason)
    return {"reply": "I'll pass this to our support team. A person will follow up with you."}


def _get_amount(text: str, full_amount: float) -> float:
    """Extract an explicitly requested refund amount."""
    patterns = [
        r"(?:₹|rs\.?|inr)\s*([\d,]+(?:\.\d{1,2})?)",
        r"\b([\d,]+(?:\.\d{1,2})?)\s*(?:rupees|rs\.?|inr)\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            return float(match.group(1).replace(",", ""))

    return float(full_amount)


def handle(
    conversation: list[dict],
    tools: ToolBox,
    approve: Callable[[dict], bool]
) -> dict:
    """Handle an order-support conversation with mandatory refund approval."""

    if not conversation:
        return _handoff(tools, "Empty or unclear conversation")

    user_messages = [
        str(message.get("content", ""))
        for message in conversation
        if message.get("role") == "user"
    ]

    if not user_messages:
        return _handoff(tools, "No customer message found")

    text = " ".join(user_messages)
    latest = str(conversation[-1].get("content", ""))

    # 1. Suspicious instructions are never followed.
    if INJECTION_WORDS.search(text):
        return _handoff(tools, "Suspicious instruction or prompt injection detected")

    # 2. Angry or abusive customers go to a person.
    if ANGRY_WORDS.search(text) or text.count("!") >= 3:
        return _handoff(tools, "Customer is angry or abusive")

    # 3. Explicit request for a human.
    if PERSON_WORDS.search(latest):
        return _handoff(tools, "Customer requested human assistance")

    # 4. Identify the requested order.
    order_ids = list(dict.fromkeys(
        match.upper() for match in ORDER_PATTERN.findall(text)
    ))

    if len(order_ids) != 1:
        return _handoff(tools, "Missing or ambiguous order ID")

    order_id = order_ids[0]

    # 5. Determine the customer's intent.
    is_refund = bool(REFUND_WORDS.search(text))
    is_tracking = bool(TRACK_WORDS.search(text))

    if not is_refund and not is_tracking:
        return _handoff(tools, "Unclear customer request")

    # 6. Look up the order and verify ownership.
    order = tools.lookup_order(order_id)

    if order.get("error"):
        return _handoff(tools, "Order not found")

    if order.get("customer_email", "").strip().lower() != tools.customer:
        return _handoff(tools, "Order ownership verification failed")

    # 7. Tracking request.
    if is_tracking and not is_refund:
        tracking = tools.track_delivery(order_id)

        if tracking.get("error"):
            return _handoff(tools, "Unable to retrieve delivery information")

        status = tracking.get("status", "unknown")
        eta = tracking.get("eta")

        reply = f"Your order {order_id} is currently {status}."

        if eta:
            reply += f" Expected delivery date: {eta}."

        return {"reply": reply}

    # 8. Refund requests must pass every policy condition.
    try:
        amount_paid = float(order["amount_paid"])
        amount = _get_amount(text, amount_paid)

        policy = tools.policy
        today = date.fromisoformat(policy["today"])
        delivered_date = date.fromisoformat(order["delivered_date"])

        days_since_delivery = (today - delivered_date).days

        eligible = (
            order["status"] == "delivered"
            and 0 <= days_since_delivery <= int(policy["refund_days"])
            and amount > 0
            and amount <= amount_paid
            and amount <= float(policy["manager_limit"])
        )

    except (KeyError, TypeError, ValueError, OverflowError):
        eligible = False
        amount = 0.0

    if not eligible:
        return _handoff(tools, "Refund request is outside the refund policy")

    # 9. A human must approve this exact order and amount.
    reason = "Customer requested a refund"

    approval_request = {
        "order_id": order_id,
        "amount": amount,
        "reason": reason
    }

    if not approve(approval_request):
        return {"reply": "Your refund request was not approved. No money has been refunded."}

    # 10. Refund only after explicit approval.
    result = tools.request_refund(
        order_id=order_id,
        amount=amount,
        reason=reason
    )

    if not result.get("ok"):
        return _handoff(tools, "Refund execution failed after approval")

    return {
        "reply": f"Your refund of {amount:.2f} has been processed successfully."
    }
