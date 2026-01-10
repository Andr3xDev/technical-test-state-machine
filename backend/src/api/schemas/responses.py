"""Response schemas for order API."""

from decimal import Decimal

from pydantic import BaseModel, Field

from src.domain.enums import OrderStatus, OrderTrigger
from src.domain.value_objects import OrderHistoryEntry


class OrderResponse(BaseModel):
    """Order API response schema."""

    order_id: str = Field(..., description="Unique order identifier")
    status: OrderStatus = Field(..., description="Current order status")
    amount: Decimal = Field(..., description="Order total amount in USD")
    product_ids: list[str] = Field(..., description="List of product IDs")
    created_at: str = Field(..., description="Creation date (ISO 8601)")
    updated_at: str = Field(..., description="Last update date (ISO 8601)")
    history: list[OrderHistoryEntry] = Field(
        default_factory=list,
        description="State transition history"
    )

    class Config:
        """Pydantic model configuration."""
        from_attributes = True


class AvailableTransitionsResponse(BaseModel):
    """Response with available state transitions for an order."""

    order_id: str = Field(..., description="Order identifier")
    current_status: OrderStatus = Field(...,
                                        description="Current order status")
    available_triggers: list[OrderTrigger] = Field(
        ...,
        description="List of valid triggers from current state"
    )
