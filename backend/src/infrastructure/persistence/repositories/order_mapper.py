"""Mapper between domain and persistence models."""

from src.domain.entities.order import OrderModel
from src.infrastructure.persistence.repositories.order_entity import OrderEntity


class OrderMapper:
    """Converts between OrderModel (domain) and OrderEntity (persistence)."""

    @staticmethod
    def to_entity(order: OrderModel) -> OrderEntity:
        """
        Domain → Persistence: Adds DynamoDB keys.

        Args:
            order: Pure domain model

        Returns:
            OrderEntity with pk/sk
        """
        return OrderEntity(
            pk=f"ORDER#{order.order_id}",
            sk="METADATA",
            **order.model_dump(),
        )

    @staticmethod
    def to_domain(entity: OrderEntity) -> OrderModel:
        """
        Persistence → Domain: Removes DynamoDB keys.

        Args:
            entity: DynamoDB entity

        Returns:
            Pure domain model
        """
        data = entity.model_dump(exclude={"pk", "sk"})
        return OrderModel(**data)
