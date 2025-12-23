from decimal import Decimal

from pydantic import BaseModel, Field

from src.domain.enums import OrderStatus
from src.domain.models.orden_history import OrderHistoryEntry


class OrderModel(BaseModel):
    """Domain representation of a Purchase Order.

    This model is following with the persistence strategy
    due to the inclusion of partition and sort keys.
    """
    pk: str = Field(
        ...,
        alias="pk",
        description="DynamoDB Partition Key. Format: ORDER#{order_id}",
        examples=["ORDER#a1b2c3d4"]
    )
    sk: str = Field(
        default="METADATA",
        alias="sk",
        description="Sort Key. Constant 'METADATA' for the main order item."
    )
    order_id: str = Field(
        ...,
        description="Unique, human-readable identifier for the order."
    )
    status: OrderStatus = Field(
        ...,
        description="Current state of the order flow."
    )
    amount: Decimal = Field(
        ...,
        gt=0,
        description="Total order value. NOTE: Standard float precision applies."
    )
    product_ids: list[str] = Field(
        ...,
        description="List of product IDs (SKUs) contained in the order."
    )
    created_at: str = Field(
        ...,
        description="Creation date in ISO 8601 format."
    )
    updated_at: str = Field(
        ...,
        description="Last modification date in ISO 8601 format."
    )
    history: list[OrderHistoryEntry] = Field(
        default_factory=list,
        description="Chronological history of state changes."
    )

    class Config:
        populate_by_name = True
