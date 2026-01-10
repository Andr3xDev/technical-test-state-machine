"""Core application configuration and utilities."""

from src.api.middleware import register_exception_handlers
from src.core.config import get_settings
from src.core.dependencies import get_order_service

__all__ = ["get_settings", "get_order_service", "register_exception_handlers"]
