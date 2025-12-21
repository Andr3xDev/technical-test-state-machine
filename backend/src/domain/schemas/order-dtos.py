from datetime import UTC, datetime
from typing import Any

from backend.src.domain.enums.enums import OrderStatus, OrderTrigger
from pydantic import BaseModel, Field


class OrderHistoryEntry(BaseModel):
    """Representa una foto inmutable de un cambio de estado"""
    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat()
    )
    trigger: OrderTrigger
    from_state: str
    to_state: OrderStatus
    metadata: dict[str, Any] = Field(default_factory=dict)
    actor: str | None = "system"
