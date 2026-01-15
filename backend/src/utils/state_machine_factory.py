"""Factory for creating the appropriate state machine based on order type."""

from src.domain.entities.order import OrderModel
from src.domain.enums import OrderStatus
from src.utils.international_state_machine import InternationalOrderStateMachine
from src.utils.state_machine import OrderStateMachine


class StateMachineFactory:
    """
    Factory for creating the appropriate state machine for an order.

    Automatically selects between domestic and international state machines
    based on order characteristics.
    """

    @staticmethod
    def create(order: OrderModel) -> OrderStateMachine:
        """
        Create appropriate state machine for the given order.

        Args:
            order: The order model to create a state machine for

        Returns:
            OrderStateMachine or InternationalOrderStateMachine depending on order type
        """
        return StateMachineFactory.create_from_countries(
            order.origin_country,
            order.destination_country,
            order.status,
        )

    @staticmethod
    def create_from_countries(
        origin_country: str,
        destination_country: str,
        current_state: OrderStatus,
    ) -> OrderStateMachine:
        """
        Create appropriate state machine based on origin and destination countries.

        Args:
            origin_country: ISO country code of origin
            destination_country: ISO country code of destination
            current_state: Current order status

        Returns:
            OrderStateMachine or InternationalOrderStateMachine
        """
        is_international = origin_country.upper() != destination_country.upper()

        if is_international:
            return InternationalOrderStateMachine(current_state)

        return OrderStateMachine(current_state)

    @staticmethod
    def is_international_order(order: OrderModel) -> bool:
        """
        Check if an order is international.

        Args:
            order: The order to check

        Returns:
            True if order crosses country borders
        """
        return order.origin_country.upper() != order.destination_country.upper()
