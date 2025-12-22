"""Output DTOs for order API responses."""

from decimal import Decimal

from pydantic import BaseModel, Field

from src.domain.enums import OrderStatus
from src.domain.models import OrderHistoryEntry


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
