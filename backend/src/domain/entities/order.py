"""Order domain model - Pure business entity without persistence concerns."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

from pydantic import BaseModel, Field

from src.domain.enums import OrderStatus
from src.domain.value_objects.order_history import OrderHistoryEntry

if TYPE_CHECKING:
    from typing import Self


class OrderModel(BaseModel):
    """
    Pure domain model representing a purchase order.

    Contains only business logic, independent of storage implementation.
    """

    order_id: str = Field(..., description="Unique identifier")
    status: OrderStatus = Field(..., description="Current state")
    amount: Decimal = Field(..., gt=0, description="Total value")
    product_ids: list[str] = Field(..., description="Product SKUs")
    created_at: str = Field(..., description="Creation timestamp (ISO 8601)")
    updated_at: str = Field(...,
                            description="Last update timestamp (ISO 8601)")
    history: list[OrderHistoryEntry] = Field(
        default_factory=list, description="State transition history"
    )

    @classmethod
    def create_new(cls: type["Self"], amount: Decimal, product_ids: list[str]) -> "Self":
        """
        Factory method to create a new order with proper defaults.

        Encapsulates order creation logic and timestamp generation.

        Args:
            amount: Order total value
            product_ids: List of product SKUs

        Returns:
            New OrderModel instance
        """
        timestamp = datetime.now(UTC).isoformat()
        return cls(
            order_id=str(uuid4()),
            status=OrderStatus.PENDING,
            amount=amount,
            product_ids=product_ids,
            created_at=timestamp,
            updated_at=timestamp,
            history=[],
        )

    def apply_transition(
        self, new_status: OrderStatus, history_entry: OrderHistoryEntry
    ) -> None:
        """
        Apply a state transition to this order.

        Encapsulates the logic of updating status, timestamp, and history.

        Args:
            new_status: The new status to apply
            history_entry: The history entry to record
        """
        self.status = new_status
        self.updated_at = datetime.now(UTC).isoformat()
        self.history.append(history_entry)
