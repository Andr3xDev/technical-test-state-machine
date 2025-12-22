"""Domain schemas - DTOs for request/response validation."""

from src.domain.schemas.input_dto import OrderCreate, OrderEvent
from src.domain.schemas.output_dto import OrderResponse

__all__ = [
    # Input DTOs
    "OrderCreate",
    "OrderEvent",
    # Output DTOs
    "OrderResponse",
]
