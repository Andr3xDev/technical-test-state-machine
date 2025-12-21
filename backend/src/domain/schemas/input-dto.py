from typing import Any

from backend.src.domain.enums.enums import OrderTrigger
from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    """Payload para POST /orders"""
    product_ids: list[str] = Field(..., min_length=1,
                                   description="Debe tener al menos un producto")
    amount: float = Field(..., gt=0,
                          description="Monto en USD, debe ser positivo")


class OrderEvent(BaseModel):
    """Payload para POST /orders/{id}/event"""
    event_type: OrderTrigger
    metadata: dict[str, Any] = Field(default_factory=dict)
