"""International Order State Machine - Manages cross-border order transitions."""

from typing import Any

from src.domain.enums import OrderStatus, OrderTrigger
from src.utils.state_machine import OrderStateMachine


class InternationalOrderStateMachine(OrderStateMachine):
    """
    State machine for international orders with customs and cross-border logistics.

    Extends the base OrderStateMachine to include additional states and transitions
    required for international shipping, customs clearance, and cross-border compliance.
    """

    _transitions: list[dict[str, Any]] = [
        # Normal flow (same as base)
        {
            "trigger": OrderTrigger.VERIFY_BIOMETRIC.value,
            "source": OrderStatus.PENDING.value,
            "dest": OrderStatus.ON_HOLD.value,
        },
        {
            "trigger": OrderTrigger.NO_VERIFICATION.value,
            "source": OrderStatus.PENDING.value,
            "dest": OrderStatus.PENDING_PAYMENT.value,
        },
        {
            "trigger": OrderTrigger.PAYMENT_SUCCESS.value,
            "source": OrderStatus.PENDING_PAYMENT.value,
            "dest": OrderStatus.CONFIRMED.value,
        },
        {
            "trigger": OrderTrigger.PREPARE_SHIPMENT.value,
            "source": OrderStatus.CONFIRMED.value,
            "dest": OrderStatus.PROCESSING.value,
        },

        # International shipping flow - replaces direct dispatch
        {
            "trigger": OrderTrigger.SUBMIT_CUSTOMS.value,
            "source": OrderStatus.PROCESSING.value,
            "dest": OrderStatus.CUSTOMS_PENDING.value,
        },
        {
            "trigger": OrderTrigger.CUSTOMS_APPROVED.value,
            "source": OrderStatus.CUSTOMS_PENDING.value,
            "dest": OrderStatus.CUSTOMS_CLEARED.value,
        },
        {
            "trigger": OrderTrigger.CUSTOMS_REJECTED.value,
            "source": OrderStatus.CUSTOMS_PENDING.value,
            "dest": OrderStatus.ON_HOLD.value,
        },
        {
            "trigger": OrderTrigger.DISPATCH_INTERNATIONAL.value,
            "source": OrderStatus.CUSTOMS_CLEARED.value,
            "dest": OrderStatus.IN_TRANSIT_INTERNATIONAL.value,
        },
        {
            "trigger": OrderTrigger.ARRIVE_DESTINATION.value,
            "source": OrderStatus.IN_TRANSIT_INTERNATIONAL.value,
            "dest": OrderStatus.SHIPPED.value,
        },
        {
            "trigger": OrderTrigger.DELIVER_ITEM.value,
            "source": OrderStatus.SHIPPED.value,
            "dest": OrderStatus.DELIVERED.value,
        },

        # Return flow (same as base)
        {
            "trigger": OrderTrigger.INITIATE_RETURN.value,
            "source": OrderStatus.DELIVERED.value,
            "dest": OrderStatus.RETURNING.value,
        },
        {
            "trigger": OrderTrigger.RECEIVE_RETURN.value,
            "source": OrderStatus.RETURNING.value,
            "dest": OrderStatus.RETURNED.value,
        },
        {
            "trigger": OrderTrigger.PROCESS_REFUND.value,
            "source": OrderStatus.RETURNED.value,
            "dest": OrderStatus.REFUNDED.value,
        },

        # Hold & verification
        {
            "trigger": OrderTrigger.VERIFICATION_SUCCESS.value,
            "source": OrderStatus.ON_HOLD.value,
            "dest": OrderStatus.PENDING_PAYMENT.value,
        },
        {
            "trigger": OrderTrigger.VERIFICATION_FAILED.value,
            "source": OrderStatus.ON_HOLD.value,
            "dest": OrderStatus.CANCELLED.value,
        },

        # Delivery issues
        {
            "trigger": OrderTrigger.DELIVERY_ISSUE.value,
            "source": [
                OrderStatus.SHIPPED.value,
                OrderStatus.IN_TRANSIT_INTERNATIONAL.value,
            ],
            "dest": OrderStatus.ON_HOLD.value,
        },

        # Exceptions - cancel from multiple states (including international states)
        {
            "trigger": OrderTrigger.PAYMENT_FAILED.value,
            "source": OrderStatus.PENDING_PAYMENT.value,
            "dest": OrderStatus.CANCELLED.value,
        },
        {
            "trigger": OrderTrigger.CANCEL_ORDER.value,
            "source": [
                OrderStatus.PENDING.value,
                OrderStatus.ON_HOLD.value,
                OrderStatus.PENDING_PAYMENT.value,
                OrderStatus.CONFIRMED.value,
                OrderStatus.PROCESSING.value,
                OrderStatus.CUSTOMS_PENDING.value,
                OrderStatus.CUSTOMS_CLEARED.value,
                OrderStatus.IN_TRANSIT_INTERNATIONAL.value,
                OrderStatus.SHIPPED.value,
            ],
            "dest": OrderStatus.CANCELLED.value,
        },
    ]
