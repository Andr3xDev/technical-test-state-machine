"""
Dependency injection container
Provides application-wide dependencies following dependency inversion principle
"""
from functools import lru_cache

from backend.src.core.config import get_settings
from backend.src.repositories.dynamo_repository import DynamoDBRepository
from backend.src.services.order_service import OrderService


@lru_cache
def get_repository() -> DynamoDBRepository:
    """
    Get or create DynamoDB repository instance

    Returns:
        DynamoDBRepository: Singleton repository instance
    """
    settings = get_settings()
    return DynamoDBRepository(settings=settings)


def get_order_service(
    repository: DynamoDBRepository | None = None,
) -> OrderService:
    """
    Get OrderService instance with injected dependencies

    Args:
        repository: Optional repository instance

    Returns:
        OrderService: Service instance with dependencies
    """
    if repository is None:
        repository = get_repository()
    return OrderService(repository=repository)
