"""DynamoDB persistence entity for orders."""

from decimal import Decimal

from pydantic import BaseModel, Field

from src.domain.enums import OrderStatus
from src.domain.value_objects.order_history import OrderHistoryEntry


class OrderEntity(BaseModel):
    """
    DynamoDB-specific schema with partition and sort keys.

    Separated from domain model to keep storage concerns isolated.
    """

    pk: str = Field(..., alias="pk",
                    description="Partition Key: ORDER#{order_id}")
    sk: str = Field(..., alias="sk", description="Sort Key: METADATA")
    order_id: str = Field(..., description="Unique identifier")
    status: OrderStatus = Field(..., description="Current state")
    amount: Decimal = Field(..., gt=0, description="Total value")
    product_ids: list[str] = Field(..., description="Product SKUs")
    origin_country: str = Field(..., description="Country of origin")
    destination_country: str = Field(..., description="Destination country")
    taxes: int = Field(..., ge=0, description="Tax percentage as integer")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")
    history: list[OrderHistoryEntry] = Field(
        default_factory=list, description="State transitions"
    )

    class Config:
        """Pydantic configuration."""

        populate_by_name = True
