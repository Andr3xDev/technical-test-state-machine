"""Request schemas for order operations."""

from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from src.domain.enums import OrderTrigger


class OrderCreate(BaseModel):
    """Order creation request payload."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "product_ids": ["PROD-001", "PROD-002"],
                "amount": "199.99",
                "origin_country": "USA",
                "destination_country": "MEX"
            }
        }
    )

    product_ids: list[str] = Field(
        ...,
        min_length=1,
        description="List of product IDs in the order"
    )
    amount: Decimal = Field(
        ...,
        gt=0,
        description="Order total amount in USD"
    )
    origin_country: str = Field(
        ...,
        min_length=1,
        description="Country of origin"
    )
    destination_country: str = Field(
        ...,
        min_length=1,
        description="Destination country"
    )
    taxes: int = Field(
        default=0,
        ge=0,
        description="Tax amount (calculated automatically by business rules)"
    )


class OrderEvent(BaseModel):
    """Event payload for triggering order state transitions."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "event_type": "verify_biometric",
                "actor": "user123",
                "metadata": {"biometric_score": "0.98"}
            }
        }
    )

    event_type: OrderTrigger = Field(
        ...,
        description="Event that triggers the state transition"
    )
    actor: str | None = Field(
        default="system",
        description="User or system that executed the action"
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional event context information"
    )
