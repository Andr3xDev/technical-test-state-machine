"""
Order Controller
REST API endpoints for order management
Clean implementation using dependency injection and global error handling
"""
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, Query, status

from src.core import get_order_service
from src.domain import (
    AvailableTransitionsResponse,
    OrderCreate,
    OrderEvent,
    OrderResponse,
)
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
    summary="Get all orders",
    description="Retrieves a list of all orders with optional pagination",
)
def get_all_orders(
    service: Annotated[OrderService, Depends(get_order_service)],
    limit: Annotated[
        int, Query(ge=1, le=100, description="Maximum number of orders to return")
    ] = 50,
) -> list[OrderResponse]:
    """
    Get all orders

    Args:
        limit: Maximum number of orders to return (1-100, default: 50)
        service: Injected order service

    Returns:
        list[OrderResponse]: List of orders
    """
    result: list[OrderResponse] = service.get_all_orders(limit=limit)
    return result


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order status",
    description="""Triggers a state transition using business event triggers.
    
    The system validates that the transition is allowed based on the current state
    and maintains a complete audit trail in the order history.
    
    Examples:
    - deliver_item: Mark shipped order as delivered
    - delivery_issue: Put shipped order on hold due to delivery problems
    - cancel_order: Cancel order (from most states)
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
    Update order status via state machine transition.

    This endpoint validates that the requested state transition is valid
    according to business rules and creates a history entry.

    Args:
        order_id: The order ID to update
        event: Event containing trigger and optional metadata
        service: Injected order service

    Returns:
        OrderResponse: Updated order with new status and history entry

    Raises:
        404: Order not found
        400: Invalid trigger for current state
    """
    return service.update_order_status(
        order_id=order_id,
        trigger=event.event_type,
        metadata=event.metadata,
        actor=None,  # Could be extracted from JWT in production
    )


@router.get(
    "/{order_id}/available-transitions",
    response_model=AvailableTransitionsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get available state transitions",
    description="""Returns the current order status and list of valid triggers.
    
    This endpoint is essential for frontend applications to:
    - Display only valid action buttons for the current state
    - Prevent invalid state transition attempts
    - Provide dynamic UI based on order lifecycle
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
    Get available state transitions for an order.

    This endpoint helps frontend applications determine which actions
    are valid for the current order state, enabling dynamic UIs.

    Args:
        order_id: The order ID to check
        service: Injected order service

    Returns:
        AvailableTransitionsResponse: Current status and available triggers

    Raises:
        404: Order not found
    """
    return service.get_available_transitions(order_id)
