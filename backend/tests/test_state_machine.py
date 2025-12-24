"""
Unit tests for OrderStateMachine.
Tests state transition logic and business rules.
"""

import pytest

from src.domain import OrderStatus, OrderTrigger
from src.utils import OrderStateMachine


class TestStateTransitions:
    """Test suite for valid state transitions."""

    def test_pending_to_pending_payment_no_verification(self) -> None:
        """Should transition from PENDING to PENDING_PAYMENT via NO_VERIFICATION."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.PENDING)

        # Act
        new_state = state_machine.transition(OrderTrigger.NO_VERIFICATION)

        # Assert
        assert new_state == OrderStatus.PENDING_PAYMENT
        assert state_machine.get_current_state() == OrderStatus.PENDING_PAYMENT

    def test_pending_to_on_hold_biometric_verification(self) -> None:
        """Should transition from PENDING to ON_HOLD via VERIFY_BIOMETRIC."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.PENDING)

        # Act
        new_state = state_machine.transition(OrderTrigger.VERIFY_BIOMETRIC)

        # Assert
        assert new_state == OrderStatus.ON_HOLD
        assert state_machine.get_current_state() == OrderStatus.ON_HOLD

    def test_on_hold_verification_failed(self) -> None:
        """Should transition from ON_HOLD to CANCELLED via VERIFICATION_FAILED."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.ON_HOLD)

        # Act
        new_state = state_machine.transition(OrderTrigger.VERIFICATION_FAILED)

        # Assert
        assert new_state == OrderStatus.CANCELLED


class TestCancelTransitions:
    """Test suite for cancel transitions from multiple states."""

    def test_cancel_from_valid_states(self) -> None:
        """Should allow cancellation from cancellable states."""
        # Test a representative sample instead of all states
        cancellable_states = [
            OrderStatus.PENDING,
            OrderStatus.PENDING_PAYMENT,
            OrderStatus.SHIPPED,
        ]

        for initial_status in cancellable_states:
            state_machine = OrderStateMachine(current_state=initial_status)
            new_state = state_machine.transition(OrderTrigger.CANCEL_ORDER)
            assert new_state == OrderStatus.CANCELLED

    def test_cannot_cancel_from_final_states(self) -> None:
        """Should not allow cancellation from final states."""
        from transitions.core import MachineError

        # Test representative final states
        final_states = [OrderStatus.DELIVERED, OrderStatus.CANCELLED]

        for final_status in final_states:
            state_machine = OrderStateMachine(current_state=final_status)
            with pytest.raises(MachineError):
                state_machine.transition(OrderTrigger.CANCEL_ORDER)


class TestCanTransition:
    """Test suite for checking if transitions are valid."""

    def test_can_transition_valid(self) -> None:
        """Should return True for valid transitions."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.PENDING)

        # Act & Assert
        assert state_machine.can_transition(
            OrderTrigger.NO_VERIFICATION) is True
        assert state_machine.can_transition(
            OrderTrigger.VERIFY_BIOMETRIC) is True

    def test_can_transition_invalid(self) -> None:
        """Should return False for invalid transitions."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.PENDING)

        # Act & Assert
        assert state_machine.can_transition(OrderTrigger.DELIVER_ITEM) is False
        assert state_machine.can_transition(
            OrderTrigger.PROCESS_REFUND) is False


class TestGetAvailableTransitions:
    """Test suite for retrieving available transitions."""

    def test_get_available_transitions_cancelled(self) -> None:
        """Should return empty list for terminal state CANCELLED."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.CANCELLED)

        # Act
        available = state_machine.get_available_transitions()

        # Assert
        assert len(available) == 0


class TestGetCurrentState:
    """Test suite for retrieving current state."""

    def test_get_current_state_initial(self) -> None:
        """Should return initial state correctly."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.CONFIRMED)

        # Act
        current = state_machine.get_current_state()

        # Assert
        assert current == OrderStatus.CONFIRMED


class TestCompleteOrderFlow:
    """Test suite for complete order lifecycle scenarios."""

    def test_successful_order_flow(self) -> None:
        """Should complete full happy path: PENDING -> DELIVERED."""
        # Arrange
        state_machine = OrderStateMachine(current_state=OrderStatus.PENDING)

        # Act & Assert: Full lifecycle
        state_machine.transition(OrderTrigger.NO_VERIFICATION)
        assert state_machine.get_current_state() == OrderStatus.PENDING_PAYMENT

        state_machine.transition(OrderTrigger.PAYMENT_SUCCESS)
        assert state_machine.get_current_state() == OrderStatus.CONFIRMED

        state_machine.transition(OrderTrigger.PREPARE_SHIPMENT)
        assert state_machine.get_current_state() == OrderStatus.PROCESSING

        state_machine.transition(OrderTrigger.DISPATCH_ITEM)
        assert state_machine.get_current_state() == OrderStatus.SHIPPED

        state_machine.transition(OrderTrigger.DELIVER_ITEM)
        assert state_machine.get_current_state() == OrderStatus.DELIVERED
