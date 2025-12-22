"""Core application configuration and utilities."""

from src.core.config import get_settings
from src.core.dependencies import get_order_service
from src.core.error_handler import register_exception_handlers

__all__ = ["get_settings", "get_order_service", "register_exception_handlers"]
