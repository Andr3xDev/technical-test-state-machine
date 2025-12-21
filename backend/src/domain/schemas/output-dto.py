
from backend.src.domain.enums.enums import OrderStatus
from backend.src.domain.models.orden_history import OrderHistoryEntry
from pydantic import BaseModel


class OrderResponse(BaseModel):
    order_id: str
    status: OrderStatus
    amount: float
    product_ids: list[str]
    created_at: str
    updated_at: str
    history: list[OrderHistoryEntry] = []

    class Config:
        from_attributes = True
