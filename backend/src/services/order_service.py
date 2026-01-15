"""Order Service - Business logic for order management."""

from __future__ import annotations

from src.api.schemas import (
    AvailableTransitionsResponse,
    OrderCreate,
    OrderFilters,
    OrderResponse,
    SortOrder,
)
from src.domain import (
    InvalidTriggerError,
    OrderCreationError,
    OrderModel,
    OrderNotFoundError,
    OrderTrigger,
    OrderUpdateError,
    RuleConfiguration,
    RuleEngine,
)
from src.infrastructure.persistence import IOrderRepository
from src.utils import StateMachineFactory


class OrderService:
    """Service layer for order operations"""

    def __init__(
        self,
        repository: IOrderRepository,
        creation_engine: RuleEngine | None = None,
        calculation_engine: RuleEngine | None = None,
        action_engine: RuleEngine | None = None,
    ) -> None:
        """
        Initialize the order service with repository and rule engines.

        Args:
            repository: Order repository instance
            creation_engine: Engine for one-time creation rules (taxes, etc.)
            calculation_engine: Engine for calculation rules on updates
            action_engine: Engine for action rules (tickets, notifications, etc.)
        """
        self.repository = repository
        self.creation_engine = creation_engine or RuleEngine(
            RuleConfiguration.get_creation_rules()
        )
        self.calculation_engine = calculation_engine or RuleEngine(
            RuleConfiguration.get_calculation_rules()
        )
        self.action_engine = action_engine or RuleEngine(
            RuleConfiguration.get_action_rules()
        )

    def create_order(self, order_data: OrderCreate) -> OrderResponse:
        """
        Create a new order.

        Executes creation rules (one-time calculations) before saving.

        Args:
            order_data: Order creation data

        Returns:
            OrderResponse: Created order information

        Raises:
            OrderCreationError: If order creation fails
        """
        try:
            order = OrderModel.create_new(
                amount=order_data.amount,
                product_ids=order_data.product_ids,
                origin_country=order_data.origin_country,
                destination_country=order_data.destination_country,
                taxes=order_data.taxes,
            )

            # Execute CREATION rules BEFORE saving (one-time only)
            self.creation_engine.run(order)

            # Save order with calculated values
            created_order = self.repository.create(order)

            # Execute action rules AFTER saving
            self.action_engine.run(created_order)

            return OrderResponse.model_validate(created_order)
        except Exception as e:
            raise OrderCreationError(str(e)) from e

    def get_order_by_id(self, order_id: str) -> OrderResponse:
        """
        Get an order by its ID

        Args:
            order_id: The order ID to retrieve

        Returns:
            OrderResponse: Order information

        Raises:
            OrderNotFoundError: If order not found
        """
        order = self.repository.get_by_id(order_id)
        return OrderResponse.model_validate(order)

    def get_all_orders(
        self, filters: OrderFilters | None = None
    ) -> list[OrderResponse]:
        """
        Retrieve orders with optional filtering, sorting, and pagination.

        Args:
            filters: Optional filter criteria including:
                - order_id_contains: Partial ID match
                - status: Filter by order status
                - date_from/date_to: Date range filter
                - sort_by_date: Sort direction (asc/desc)
                - limit: Maximum results per page
                - offset: Number of results to skip

        Returns:
            list[OrderResponse]: Filtered, sorted, and paginated orders
        """
        # Use default filters if none provided
        if filters is None:
            filters = OrderFilters()

        # Pass filters to repository
        orders = self.repository.list(
            limit=filters.limit + filters.offset,  # Get enough for pagination
            status=filters.status,
            order_id_contains=filters.order_id_contains,
            date_from=filters.get_date_from(),
            date_to=filters.get_date_to(),
        )

        # Apply sorting
        sorted_orders = self._apply_sorting(
            orders, filters.sort_by_date)

        # Apply pagination offset
        start = filters.offset
        end = start + filters.limit
        paginated_orders = sorted_orders[start:end]

        return [OrderResponse.model_validate(order) for order in paginated_orders]

    def _apply_sorting(
        self, orders: list[OrderModel], sort_order: SortOrder
    ) -> list[OrderModel]:
        """Sort orders by creation date."""
        reverse = sort_order == SortOrder.DESC
        return sorted(orders, key=lambda order: order.created_at, reverse=reverse)

    def update_order_status(
        self,
        order_id: str,
        trigger: OrderTrigger,
        metadata: dict[str, str] | None = None,
        actor: str | None = None,
    ) -> OrderResponse:
        """
        Update order status via state machine transition.

        Executes calculation rules (if any) before saving and action rules after.
        Note: Creation rules (like tariff) are NOT re-applied here.

        Args:
            order_id: Order to update
            trigger: Event to apply
            metadata: Optional metadata
            actor: Who triggered the action

        Returns:
            OrderResponse: Updated order

        Raises:
            OrderNotFoundError: If order not found
            InvalidTriggerError: If transition not valid
            OrderUpdateError: If update fails
        """
        try:
            order = self.repository.get_by_id(order_id)
            state_machine = StateMachineFactory.create(order)

            result = state_machine.execute_transition(
                trigger=trigger,
                metadata=metadata,
                actor=actor or "system",
            )

            if not result.success:
                raise InvalidTriggerError(
                    trigger=trigger.value,
                    current_state=result.from_state.value,
                    order_id=order_id,
                )

            if result.history_entry:
                order.apply_transition(result.to_state, result.history_entry)

            # Execute calculation rules BEFORE saving (if any)
            # Note: tariff rule is NOT here - only runs on creation
            self.calculation_engine.run(order)

            # Save order with updated calculations
            updated_order = self.repository.update(order)

            # Execute action rules AFTER saving
            self.action_engine.run(updated_order)

            return OrderResponse.model_validate(updated_order)

        except (InvalidTriggerError, OrderNotFoundError):
            raise
        except Exception as e:
            raise OrderUpdateError(order_id=order_id, reason=str(e)) from e

    def get_available_transitions(self, order_id: str) -> AvailableTransitionsResponse:
        """
        Get available state transitions for an order.

        Args:
            order_id: The order ID to check

        Returns:
            AvailableTransitionsResponse: Current status and available triggers

        Raises:
            OrderNotFoundError: If order not found
        """
        order = self.repository.get_by_id(order_id)
        state_machine = StateMachineFactory.create(order)
        available_triggers = state_machine.get_available_transitions()

        return AvailableTransitionsResponse(
            order_id=order_id,
            current_status=order.status,
            available_triggers=available_triggers,
        )
