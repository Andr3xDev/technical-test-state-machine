"""
Order State Machine Configuration.

This module defines the state machine for order lifecycle management
using the transitions library. It ensures valid state transitions and
maintains business rules for order flow.
"""

from typing import Any

from transitions import Machine

from src.domain.enums import OrderStatus, OrderTrigger


class OrderStateMachine:
    """
    State machine for order lifecycle management.

    This class encapsulates the state transition logic for orders,
    ensuring only valid transitions occur according to business rules.

    Example:
        >>> sm = OrderStateMachine(current_state=OrderStatus.PENDING)
        >>> sm.can_transition(OrderTrigger.NO_VERIFICATION)
        True
        >>> sm.transition(OrderTrigger.NO_VERIFICATION)
        >>> sm.state
        'PendingPayment'
    """

    # State machine configuration with all valid transitions
    _transitions: list[dict[str, Any]] = [
        # Normal flow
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
        {
            "trigger": OrderTrigger.DISPATCH_ITEM.value,
            "source": OrderStatus.PROCESSING.value,
            "dest": OrderStatus.SHIPPED.value,
        },
        {
            "trigger": OrderTrigger.DELIVER_ITEM.value,
            "source": OrderStatus.SHIPPED.value,
            "dest": OrderStatus.DELIVERED.value,
        },
        # Return flow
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
            "source": OrderStatus.SHIPPED.value,
            "dest": OrderStatus.ON_HOLD.value,
        },
        # Exceptions - cancel from multiple states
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
                OrderStatus.SHIPPED.value,
            ],
            "dest": OrderStatus.CANCELLED.value,
        },
    ]

    def __init__(self, current_state: OrderStatus) -> None:
        """
        Initialize the state machine with a starting state.

        Args:
            current_state: The current state of the order
        """
        self.state = current_state.value
        self._machine = Machine(
            model=self,
            states=[status.value for status in OrderStatus],
            transitions=self._transitions,
            initial=current_state.value,
            auto_transitions=False,  # Disable automatic transitions
        )

    def can_transition(self, trigger: OrderTrigger) -> bool:
        """
        Check if a transition is valid from the current state.

        Args:
            trigger: The event trigger to check

        Returns:
            bool: True if the transition is allowed, False otherwise
        """
        trigger_method = f"may_{trigger.value}"
        return getattr(self, trigger_method, lambda: False)()

    def transition(self, trigger: OrderTrigger) -> OrderStatus:
        """
        Execute a state transition.

        Args:
            trigger: The event trigger to execute

        Returns:
            OrderStatus: The new state after transition

        Raises:
            AttributeError: If the trigger is not valid from current state
        """
        trigger_method = getattr(self, trigger.value)
        trigger_method()
        return OrderStatus(self.state)

    def get_current_state(self) -> OrderStatus:
        """
        Get the current state.

        Returns:
            OrderStatus: The current state enum
        """
        return OrderStatus(self.state)

    def get_available_transitions(self) -> list[OrderTrigger]:
        """
        Get all available transitions from the current state.

        Returns:
            list[OrderTrigger]: List of valid triggers from current state
        """
        available = []
        for trigger in OrderTrigger:
            if self.can_transition(trigger):
                available.append(trigger)
        return available

    def get_available_states(self) -> list[str]:
        """
        Get all possible destination states from the current state.

        Returns:
            list[str]: List of state names that can be reached from current state
        """
        available_states = []
        for transition in self._transitions:
            if transition["source"] == self.state:
                dest = transition["dest"]
                if dest not in available_states:
                    available_states.append(dest)
        return available_states
