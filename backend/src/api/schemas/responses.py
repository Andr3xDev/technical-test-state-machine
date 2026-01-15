"""Response schemas for order API."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from src.domain.enums import OrderStatus, OrderTrigger
from src.domain.value_objects import OrderHistoryEntry


class OrderResponse(BaseModel):
    """Order API response schema."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "order_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "Pending",
                "amount": "199.99",
                "product_ids": ["PROD-001", "PROD-002"],
                "origin_country": "USA",
                "destination_country": "MEX",
                "taxes": 16,
                "created_at": "2025-08-06T14:30:00Z",
                "updated_at": "2025-08-06T14:30:00Z",
                "history": []
            }
        }
    )

    order_id: str = Field(..., description="Unique order identifier")
    status: OrderStatus = Field(..., description="Current order status")
    amount: Decimal = Field(..., description="Order total amount in USD")
    product_ids: list[str] = Field(..., description="List of product IDs")
    origin_country: str = Field(..., description="Country of origin")
    destination_country: str = Field(..., description="Destination country")
    taxes: int = Field(..., description="Tax percentage as integer")
    created_at: str = Field(..., description="Creation date (ISO 8601)")
    updated_at: str = Field(..., description="Last update date (ISO 8601)")
    history: list[OrderHistoryEntry] = Field(
        default_factory=list,
        description="State transition history"
    )


class AvailableTransitionsResponse(BaseModel):
    """Response with available state transitions for an order."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "order_id": "550e8400-e29b-41d4-a716-446655440000",
                "current_status": "Pending",
                "available_triggers": ["verify_biometric", "no_verification", "cancel_order"]
            }
        }
    )

    order_id: str = Field(..., description="Order identifier")
    current_status: OrderStatus = Field(...,
                                        description="Current order status")
    available_triggers: list[OrderTrigger] = Field(
        ...,
        description="List of valid triggers from current state"
    )
