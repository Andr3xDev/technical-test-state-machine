"""
Order Controller
REST API endpoints for order management
Clean implementation using dependency injection and global error handling
"""
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from src.core.dependencies import get_order_service
from src.domain import OrderCreate, OrderResponse
from src.services.order_service import OrderService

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
