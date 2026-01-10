"""Order Controller - REST API endpoints for order management."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, status

from src.api.schemas import (
    AvailableTransitionsResponse,
    OrderCreate,
    OrderEvent,
    OrderFilters,
    OrderResponse,
)
from src.core import get_order_service
from src.services import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order",
    description="Creates a new order with the specified products and amount",
)
def create_order(
    order_data: OrderCreate,
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderResponse:
    """
    Create a new order

    Args:
        order_data: Order creation data (amount and product_ids)
        service: Injected order service

    Returns:
        OrderResponse: Created order with generated ID and PENDING status
    """
    return service.create_order(order_data)


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get order by ID",
    description="Retrieves a specific order by its unique identifier",
)
def get_order(
    order_id: Annotated[str, Path(description="The unique order identifier")],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderResponse:
    """
    Get an order by its ID

    Args:
        order_id: The order ID to retrieve
        service: Injected order service

    Returns:
        OrderResponse: Order information
    """
    return service.get_order_by_id(order_id)


@router.get(
    "",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="Get orders with filters",
    description="Retrieve orders with optional ID search, status, date range, and sorting",
)
def get_all_orders(
    filters: Annotated[OrderFilters, Depends()],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> list[OrderResponse]:
    """
    Get all orders with optional filters.

    Args:
        filters: Query filters (ID, status, dates, sorting)
        service: Injected order service

    Returns:
        list[OrderResponse]: Filtered and sorted orders
    """
    return service.get_all_orders(filters=filters)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order status",
    description="""Trigger a state transition using business events.
    
    Validates transition rules and maintains audit trail.
    """,
    responses={
        200: {"description": "Order status updated successfully"},
        400: {"description": "Invalid trigger for current order state"},
        404: {"description": "Order not found"},
    },
)
def update_order_status(
    order_id: Annotated[str, Path(description="The unique order identifier")],
    event: Annotated[
        OrderEvent,
        Body(
            description="State transition event",
            examples=[
                {
                    "event_type": "deliver_item",
                    "metadata": {"delivered_to": "John Doe", "signature": "..."}
                },
                {
                    "event_type": "delivery_issue",
                    "metadata": {"issue": "Customer not home", "retry_date": "2025-12-24"}
                },
            ],
        ),
    ],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderResponse:
    """
    Update order status via state machine.

    Args:
        order_id: Order ID to update
        event: Trigger event with metadata
        service: Injected order service

    Returns:
        OrderResponse: Updated order
    """
    return service.update_order_status(
        order_id=order_id,
        trigger=event.event_type,
        metadata=event.metadata,
        actor=event.actor,  # Now uses actor from request
    )


@router.get(
    "/{order_id}/available-transitions",
    response_model=AvailableTransitionsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get available state transitions",
    description="""Get valid state transitions for the current order state.
    
    Useful for dynamic UI rendering.
    """,
    responses={
        200: {"description": "List of available transitions"},
        404: {"description": "Order not found"},
    },
)
def get_available_transitions(
    order_id: Annotated[str, Path(description="The unique order identifier")],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> AvailableTransitionsResponse:
    """
    Get available transitions.

    Args:
        order_id: Order ID to check
        service: Injected order service

    Returns:
        AvailableTransitionsResponse: Available triggers
    """
    return service.get_available_transitions(order_id)
