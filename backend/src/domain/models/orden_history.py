from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

from src.domain.enums import OrderStatus, OrderTrigger


class OrderHistoryEntry(BaseModel):
    """Immutable record of a state transition in the order's lifecycle.
        Used to maintain a complete audit trail of the order.
    """
    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat(),
        description="Timestamp (UTC) of the event.",
        examples=["2025-08-06T14:30:00Z"]
    )
    trigger: OrderTrigger = Field(
        ...,
        description="The business event or action that triggered this change."
    )
    from_state: str = Field(
        ...,
        description="Previous state of the order before the transition."
    )
    to_state: OrderStatus = Field(
        ...,
        description="New resulting state of the order."
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary additional context."
    )
    actor: str | None = Field(
        default="system",
        description="ID of the user or service that initiated the action."
    )
