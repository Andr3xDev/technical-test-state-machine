"""
Dependency injection container
Provides application-wide dependencies following dependency inversion principle
"""
from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from src.core.config import get_settings
from src.repositories.dynamo_repository import DynamoDBOrderRepository
from src.repositories.order_repository import IOrderRepository
from src.services.order_service import OrderService


@lru_cache
def get_repository() -> IOrderRepository:
    """
    Get or create order repository instance

    Returns:
        IOrderRepository: Singleton repository instance
    """
    settings = get_settings()
    return DynamoDBOrderRepository(settings=settings)


def get_order_service(
    repository: Annotated[IOrderRepository, Depends(get_repository)]
) -> OrderService:
    """
    Get OrderService instance with injected dependencies

    Args:
        repository: Repository instance injected by FastAPI

    Returns:
        OrderService: Service instance with dependencies
    """
    return OrderService(repository=repository)
