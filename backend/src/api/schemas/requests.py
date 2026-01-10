"""Request schemas for order operations."""

from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field

from src.domain.enums import OrderTrigger


class OrderCreate(BaseModel):
    """Order creation request payload."""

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


class OrderEvent(BaseModel):
    """Event payload for triggering order state transitions."""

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
