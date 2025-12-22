"""Domain schemas module - Centralized exports for DTOs"""
from backend.src.domain.schemas.input_dto import OrderCreate, OrderEvent
from backend.src.domain.schemas.output_dto import OrderResponse

__all__ = [
    # Input DTOs
    "OrderCreate",
    "OrderEvent",
    # Output DTOs
    "OrderResponse",
]
