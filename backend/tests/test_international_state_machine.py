"""Tests for International Order State Machine."""

import pytest

from src.domain.enums import OrderStatus, OrderTrigger
from src.utils import InternationalOrderStateMachine


class TestInternationalShippingFlow:
    """Test international shipping flow with customs."""

    def test_complete_international_flow(self) -> None:
        """Should successfully complete international order flow."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.PENDING)

        # Act & Assert - Normal verification flow
        assert machine.can_transition(OrderTrigger.NO_VERIFICATION)
        result = machine.execute_transition(
            OrderTrigger.NO_VERIFICATION, actor="system"
        )
        assert result.success
        assert machine.get_current_state() == OrderStatus.PENDING_PAYMENT

        # Payment
        result = machine.execute_transition(OrderTrigger.PAYMENT_SUCCESS)
        assert result.success
        assert machine.get_current_state() == OrderStatus.CONFIRMED

        # Prepare shipment
        result = machine.execute_transition(OrderTrigger.PREPARE_SHIPMENT)
        assert result.success
        assert machine.get_current_state() == OrderStatus.PROCESSING

        # Submit to customs (international flow starts here)
        result = machine.execute_transition(OrderTrigger.SUBMIT_CUSTOMS)
        assert result.success
        assert machine.get_current_state() == OrderStatus.CUSTOMS_PENDING

        # Customs approval
        result = machine.execute_transition(OrderTrigger.CUSTOMS_APPROVED)
        assert result.success
        assert machine.get_current_state() == OrderStatus.CUSTOMS_CLEARED

        # Dispatch internationally
        result = machine.execute_transition(
            OrderTrigger.DISPATCH_INTERNATIONAL)
        assert result.success
        assert machine.get_current_state() == OrderStatus.IN_TRANSIT_INTERNATIONAL

        # Arrive at destination
        result = machine.execute_transition(OrderTrigger.ARRIVE_DESTINATION)
        assert result.success
        assert machine.get_current_state() == OrderStatus.SHIPPED

        # Final delivery
        result = machine.execute_transition(OrderTrigger.DELIVER_ITEM)
        assert result.success
        assert machine.get_current_state() == OrderStatus.DELIVERED

    def test_customs_rejection_flow(self) -> None:
        """Should handle customs rejection properly."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.CUSTOMS_PENDING)

        # Act - Customs rejects the shipment
        result = machine.execute_transition(
            OrderTrigger.CUSTOMS_REJECTED,
            metadata={"reason": "Incorrect documentation"},
            actor="customs_agent",
        )

        # Assert
        assert result.success
        assert machine.get_current_state() == OrderStatus.ON_HOLD
        assert result.history_entry is not None
        assert result.history_entry.metadata["reason"] == "Incorrect documentation"

    def test_cannot_skip_customs_process(self) -> None:
        """Should not allow skipping customs in international orders."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.PROCESSING)

        # Act & Assert - Cannot dispatch directly from processing
        assert not machine.can_transition(OrderTrigger.DISPATCH_ITEM)

        # Must go through customs
        assert machine.can_transition(OrderTrigger.SUBMIT_CUSTOMS)


class TestInternationalCancellation:
    """Test cancellation from international-specific states."""

    def test_cancel_from_customs_pending(self) -> None:
        """Should allow cancellation from customs pending."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.CUSTOMS_PENDING)

        # Act
        result = machine.execute_transition(
            OrderTrigger.CANCEL_ORDER, actor="admin"
        )

        # Assert
        assert result.success
        assert machine.get_current_state() == OrderStatus.CANCELLED

    def test_cancel_from_in_transit_international(self) -> None:
        """Should allow cancellation during international transit."""
        # Arrange
        machine = InternationalOrderStateMachine(
            OrderStatus.IN_TRANSIT_INTERNATIONAL
        )

        # Act
        result = machine.execute_transition(
            OrderTrigger.CANCEL_ORDER,
            metadata={"reason": "Customer request"},
        )

        # Assert
        assert result.success
        assert machine.get_current_state() == OrderStatus.CANCELLED


class TestInternationalAvailableTransitions:
    """Test available transitions for international states."""

    def test_customs_pending_available_transitions(self) -> None:
        """Should show correct options from customs pending."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.CUSTOMS_PENDING)

        # Act
        available = machine.get_available_transitions()

        # Assert
        assert OrderTrigger.CUSTOMS_APPROVED in available
        assert OrderTrigger.CUSTOMS_REJECTED in available
        assert OrderTrigger.CANCEL_ORDER in available
        assert OrderTrigger.DISPATCH_ITEM not in available

    def test_in_transit_international_available_transitions(self) -> None:
        """Should show correct options during international transit."""
        # Arrange
        machine = InternationalOrderStateMachine(
            OrderStatus.IN_TRANSIT_INTERNATIONAL
        )

        # Act
        available = machine.get_available_transitions()

        # Assert
        assert OrderTrigger.ARRIVE_DESTINATION in available
        assert OrderTrigger.DELIVERY_ISSUE in available
        assert OrderTrigger.CANCEL_ORDER in available


class TestInternationalDeliveryIssues:
    """Test delivery issues in international context."""

    def test_delivery_issue_from_international_transit(self) -> None:
        """Should handle delivery issues during international transit."""
        # Arrange
        machine = InternationalOrderStateMachine(
            OrderStatus.IN_TRANSIT_INTERNATIONAL
        )

        # Act
        result = machine.execute_transition(
            OrderTrigger.DELIVERY_ISSUE,
            metadata={"issue": "Package lost in transit"},
            actor="carrier",
        )

        # Assert
        assert result.success
        assert machine.get_current_state() == OrderStatus.ON_HOLD


class TestInternationalInheritance:
    """Test that international machine properly inherits base functionality."""

    def test_return_flow_works_same_as_base(self) -> None:
        """Should support return flow like base machine."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.DELIVERED)

        # Act - Initiate return
        result = machine.execute_transition(OrderTrigger.INITIATE_RETURN)
        assert result.success
        assert machine.get_current_state() == OrderStatus.RETURNING

        # Receive return
        result = machine.execute_transition(OrderTrigger.RECEIVE_RETURN)
        assert result.success
        assert machine.get_current_state() == OrderStatus.RETURNED

        # Process refund
        result = machine.execute_transition(OrderTrigger.PROCESS_REFUND)
        assert result.success
        assert machine.get_current_state() == OrderStatus.REFUNDED

    def test_biometric_verification_works(self) -> None:
        """Should support biometric verification like base machine."""
        # Arrange
        machine = InternationalOrderStateMachine(OrderStatus.PENDING)

        # Act
        result = machine.execute_transition(
            OrderTrigger.VERIFY_BIOMETRIC,
            metadata={"biometric_score": "0.95"},
        )

        # Assert
        assert result.success
        assert machine.get_current_state() == OrderStatus.ON_HOLD

        # Can proceed after verification success
        result = machine.execute_transition(OrderTrigger.VERIFICATION_SUCCESS)
        assert result.success
        assert machine.get_current_state() == OrderStatus.PENDING_PAYMENT
