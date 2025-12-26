"""
Order Service
Business logic for order management
"""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from src.domain import (
    AvailableTransitionsResponse,
    InvalidTriggerError,
    OrderCreate,
    OrderCreationError,
    OrderFilters,
    OrderHistoryEntry,
    OrderModel,
    OrderNotFoundError,
    OrderResponse,
    OrderStatus,
    OrderTrigger,
    OrderUpdateError,
    SortOrder,
)
from src.repositories import IOrderRepository
from src.utils import OrderStateMachine


class OrderService:
    """Service layer for order operations following single responsibility principle"""

    def __init__(self, repository: IOrderRepository) -> None:
        """
        Initialize the order service with repository dependency injection

        Args:
            repository: Order repository instance (injected dependency)
        """
        self.repository = repository

    def create_order(self, order_data: OrderCreate) -> OrderResponse:
        """
        Create a new order

        Args:
            order_data: Order creation data

        Returns:
            OrderResponse: Created order information

        Raises:
            OrderCreationError: If order creation fails
        """
        try:
            # Generate unique order ID
            order_id = str(uuid4())
            timestamp = datetime.now(UTC).isoformat()

            # Create order model using model_dump for cleaner mapping
            order = OrderModel(
                pk=f"ORDER#{order_id}",
                sk="METADATA",
                order_id=order_id,
                status=OrderStatus.PENDING,
                created_at=timestamp,
                updated_at=timestamp,
                history=[],
                **order_data.model_dump(),  # Extracts missing data
            )

            # Save to repository
            created_order = self.repository.create(order)

            # Return response DTO using Pydantic model_validate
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
            OrderNotFoundError: If order not found (raised by repository)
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

        # Retrieve ALL orders from repository (no limit at DB level)
        orders = self.repository.list()

        # Apply business logic filters
        filtered_orders = self._apply_filters(orders, filters)

        # Apply sorting
        sorted_orders = self._apply_sorting(
            filtered_orders, filters.sort_by_date)

        # Apply pagination (offset and limit) AFTER filtering and sorting
        start = filters.offset
        end = start + filters.limit
        paginated_orders = sorted_orders[start:end]

        return [OrderResponse.model_validate(order) for order in paginated_orders]

    def _apply_filters(
        self, orders: list[OrderModel], filters: OrderFilters
    ) -> list[OrderModel]:
        """Apply filter strategies to orders list."""
        from zoneinfo import ZoneInfo

        from src.core.config import get_settings
        from src.services.filters import (
            DateRangeFilter,
            OrderFilterStrategy,
            OrderIdFilter,
            StatusFilter,
        )

        filtered = orders
        strategies: list[OrderFilterStrategy] = []
        settings = get_settings()
        timezone = ZoneInfo(settings.TIMEZONE)

        # Build filter strategies based on criteria
        if filters.order_id_contains:
            strategies.append(OrderIdFilter(filters.order_id_contains))

        if filters.status:
            strategies.append(StatusFilter(filters.status))

        if filters.date_from or filters.date_to:
            strategies.append(
                DateRangeFilter(
                    date_from=filters.get_date_from(),
                    date_to=filters.get_date_to(),
                    timezone=timezone,
                )
            )

        # Apply all strategies sequentially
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
        metadata: dict[str, Any] | None = None,
        actor: str | None = None,
    ) -> OrderResponse:
        """
        Update order status using state machine validation.

        This method:
        1. Retrieves the order
        2. Validates the state transition using the state machine
        3. Creates a history entry
        4. Updates and persists the order

        Args:
            order_id: The order ID to update
            trigger: The trigger event to apply
            metadata: Optional metadata for the history entry
            actor: Optional actor ID (user/system) performing the action

        Returns:
            OrderResponse: Updated order information

        Raises:
            OrderNotFoundError: If order not found
            InvalidTriggerError: If trigger is not valid from current state
            OrderUpdateError: If update operation fails
        """
        try:
            # Get the current order
            order = self.repository.get_by_id(order_id)

            # Initialize state machine with current state
            state_machine = OrderStateMachine(current_state=order.status)

            # Validate the transition is possible
            if not state_machine.can_transition(trigger):
                raise InvalidTriggerError(
                    trigger=trigger.value,
                    current_state=order.status.value,
                    order_id=order_id,
                )

            # Store previous state
            previous_state = state_machine.get_current_state()

            # Get available states before transition
            available_states = state_machine.get_available_states()

            # Execute the transition
            new_state = state_machine.transition(trigger)

            # Prepare metadata with available states
            entry_metadata = metadata or {}
            entry_metadata["available_states"] = available_states

            # Create history entry
            history_entry = OrderHistoryEntry(
                trigger=trigger,
                from_state=previous_state.value,
                to_state=new_state,
                metadata=entry_metadata,
                actor=actor or "system",
            )

            # Update order
            order.status = new_state
            order.updated_at = datetime.now(UTC).isoformat()
            order.history.append(history_entry)

            # Persist changes
            updated_order = self.repository.update(order)

            return OrderResponse.model_validate(updated_order)

        except (InvalidTriggerError, OrderNotFoundError):
            # Re-raise domain exceptions as-is
            raise
        except Exception as e:
            raise OrderUpdateError(
                order_id=order_id, reason=str(e)
            ) from e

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
        state_machine = OrderStateMachine(current_state=order.status)
        available_triggers = state_machine.get_available_transitions()

        return AvailableTransitionsResponse(
            order_id=order_id,
            current_status=order.status,
            available_triggers=available_triggers,
        )
