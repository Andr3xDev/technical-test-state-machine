"""Order domain model."""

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
    """Domain model for purchase orders."""

    order_id: str = Field(..., description="Unique identifier")
    status: OrderStatus = Field(..., description="Current state")
    amount: Decimal = Field(..., gt=0, description="Total value")
    product_ids: list[str] = Field(..., description="Product SKUs")
    origin_country: str = Field(..., description="Country of origin")
    destination_country: str = Field(..., description="Destination country")
    taxes: int = Field(..., ge=0, description="Tax percentage as integer")
    created_at: str = Field(..., description="Creation timestamp (ISO 8601)")
    updated_at: str = Field(...,
                            description="Last update timestamp (ISO 8601)")
    history: list[OrderHistoryEntry] = Field(
        default_factory=list, description="State transition history"
    )

    @classmethod
    def create_new(
        cls: type["Self"],
        amount: Decimal,
        product_ids: list[str],
        origin_country: str,
        destination_country: str,
        taxes: int,
    ) -> "Self":
        """
        Create new order with defaults.

        Args:
            amount: Order total
            product_ids: Product SKUs
            origin_country: Country of origin
            destination_country: Destination country
            taxes: Tax percentage as integer

        Returns:
            New OrderModel
        """
        timestamp = datetime.now(UTC).isoformat()
        return cls(
            order_id=str(uuid4()),
            status=OrderStatus.PENDING,
            amount=amount,
            product_ids=product_ids,
            origin_country=origin_country,
            destination_country=destination_country,
            taxes=taxes,
            created_at=timestamp,
            updated_at=timestamp,
            history=[],
        )

    def apply_transition(
        self, new_status: OrderStatus, history_entry: OrderHistoryEntry
    ) -> None:
        """
        Apply state transition and record history.

        Args:
            new_status: New status
            history_entry: History entry
        """
        self.status = new_status
        self.updated_at = datetime.now(UTC).isoformat()
        self.history.append(history_entry)
