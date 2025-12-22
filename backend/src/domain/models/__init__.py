"""Domain models module - Centralized exports"""
from backend.src.domain.models.order import OrderModel
from backend.src.domain.models.orden_history import OrderHistoryEntry

__all__ = [
    "OrderModel",
    "OrderHistoryEntry",
]
