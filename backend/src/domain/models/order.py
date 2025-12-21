from backend.src.domain.enums.enums import OrderStatus
from backend.src.domain.models.orden_history import OrderHistoryEntry
from pydantic import BaseModel, Field


class OrderModel(BaseModel):
    pk: str = Field(..., alias="pk")
    sk: str = Field(default="METADATA", alias="sk")
    order_id: str
    status: OrderStatus
    amount: float
    product_ids: list[str]
    created_at: str
    updated_at: str
    history: list[OrderHistoryEntry] = Field(default_factory=list)

    class Config:
        populate_by_name = True
