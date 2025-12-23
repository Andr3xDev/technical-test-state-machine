"""Internal DTOs for order management."""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from src.domain.enums.enums import OrderStatus, OrderTrigger


class OrderHistoryEntry(BaseModel):
    """Immutable record of an order state transition."""

    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat(),
        description="ISO 8601 transition timestamp"
    )
    trigger: OrderTrigger = Field(
        ...,
        description="Event that triggered the state change"
    )
    from_state: str = Field(
        ...,
        description="Previous state before transition"
    )
    to_state: OrderStatus = Field(
        ...,
        description="New state after transition"
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional transition information"
    )
    actor: str | None = Field(
        default="system",
        description="User or system that executed the action"
    )
