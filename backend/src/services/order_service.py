"""Order Service - Business logic for order management."""

from __future__ import annotations

from zoneinfo import ZoneInfo

from src.api.schemas import (
    AvailableTransitionsResponse,
    OrderCreate,
    OrderFilters,
    OrderResponse,
    SortOrder,
)
from src.core.config import get_settings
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
from src.services.filters import DateRangeFilter, OrderIdFilter, StatusFilter
from src.utils import StateMachineFactory


class OrderService:
    """Service layer for order operations"""

    def __init__(
        self,
        repository: IOrderRepository,
        calculation_engine: RuleEngine | None = None,
        action_engine: RuleEngine | None = None,
    ) -> None:
        """
        Initialize the order service with repository and rule engines.

        Args:
            repository: Order repository instance
            calculation_engine: Engine for calculation rules (taxes, amounts, etc.)
            action_engine: Engine for action rules (tickets, notifications, etc.)
        """
        self.repository = repository
        self.calculation_engine = calculation_engine or RuleEngine(
            RuleConfiguration.get_calculation_rules()
        )
        self.action_engine = action_engine or RuleEngine(
            RuleConfiguration.get_action_rules()
        )

    def create_order(self, order_data: OrderCreate) -> OrderResponse:
        """
        Create a new order.

        Executes calculation rules before saving.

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

            # Execute calculation rules BEFORE saving
            self.calculation_engine.run(order)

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
        This method applies filters and sorting to the complete dataset before
        applying pagination. This ensures consistent results across pages.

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

        # Retrieve ALL orders from repository
        orders = self.repository.list()

        # Apply business logic filters
        filtered_orders = self._apply_filters(orders, filters)

        # Apply sorting
        sorted_orders = self._apply_sorting(
            filtered_orders, filters.sort_by_date)

        # Apply pagination after filtering and sorting
        start = filters.offset
        end = start + filters.limit
        paginated_orders = sorted_orders[start:end]

        return [OrderResponse.model_validate(order) for order in paginated_orders]

    def _apply_filters(
        self, orders: list[OrderModel], filters: OrderFilters
    ) -> list[OrderModel]:
        """Apply filter strategies to orders."""
        from src.services.filters.base import OrderFilterStrategy

        strategies: list[OrderFilterStrategy] = []

        if filters.order_id_contains:
            strategies.append(OrderIdFilter(filters.order_id_contains))

        if filters.status:
            strategies.append(StatusFilter(filters.status))

        if filters.date_from or filters.date_to:
            settings = get_settings()
            timezone = ZoneInfo(settings.TIMEZONE)
            strategies.append(
                DateRangeFilter(
                    date_from=filters.get_date_from(),
                    date_to=filters.get_date_to(),
                    timezone=timezone,
                )
            )

        filtered = orders
        for strategy in strategies:
            filtered = strategy.apply(filtered)

        return filtered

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

        Executes calculation rules before saving and action rules after saving.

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

            # Execute calculation rules BEFORE saving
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
