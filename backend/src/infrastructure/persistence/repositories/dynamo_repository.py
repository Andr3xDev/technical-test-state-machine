"""DynamoDB implementation of Order Repository."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from src.core.config import Settings
from src.domain.entities.order import OrderModel
from src.domain.exceptions.order_exceptions import (
    OrderNotFoundError,
    RepositoryError,
)
from src.infrastructure.persistence import IOrderRepository
from src.infrastructure.persistence.repositories.order_entity import OrderEntity

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import Table

logger = logging.getLogger(__name__)


class DynamoDBOrderRepository(IOrderRepository):
    """DynamoDB implementation of order repository."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._table = self._get_table()

    def _get_table(self) -> Table:
        """Initialize DynamoDB connection."""
        try:
            config: dict[str, Any] = {"region_name": self._settings.AWS_REGION}

            if self._settings.AWS_ACCESS_KEY_ID:
                config["aws_access_key_id"] = self._settings.AWS_ACCESS_KEY_ID
            if self._settings.AWS_SECRET_ACCESS_KEY:
                config["aws_secret_access_key"] = self._settings.AWS_SECRET_ACCESS_KEY
            if self._settings.AWS_SESSION_TOKEN:
                config["aws_session_token"] = self._settings.AWS_SESSION_TOKEN

            dynamodb = boto3.resource("dynamodb", **config)

            if dynamodb is None:
                raise RepositoryError(
                    operation="init_dynamodb",
                    reason="Failed to create DynamoDB resource",
                )

            table = dynamodb.Table(self._settings.TABLE_NAME)
            table.load()  # Validate table exists

            return table

        except ClientError as exc:
            error_code = exc.response["Error"]["Code"]
            raise RepositoryError(
                operation="init_dynamodb",
                reason=f"DynamoDB error: {error_code}",
            ) from exc

    def _to_entity(self, order: OrderModel) -> OrderEntity:
        """Convert domain to persistence entity."""
        return OrderEntity(
            pk=f"ORDER#{order.order_id}",
            sk="METADATA",
            **order.model_dump(),
        )

    def _to_domain(self, entity: OrderEntity) -> OrderModel:
        """Convert persistence entity to domain."""
        data = entity.model_dump(exclude={"pk", "sk"})
        return OrderModel(**data)

    def create(self, order: OrderModel) -> OrderModel:
        """Persist order to DynamoDB."""
        try:
            entity = self._to_entity(order)
            item = entity.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order
        except ClientError as exc:
            raise RepositoryError(
                operation="create_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def get_by_id(self, order_id: str) -> OrderModel:
        """Retrieve order from DynamoDB."""
        try:
            response = self._table.get_item(
                Key={"pk": f"ORDER#{order_id}", "sk": "METADATA"})

            if "Item" not in response:
                raise OrderNotFoundError(order_id)

            entity = OrderEntity(**response["Item"])
            return self._to_domain(entity)

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="get_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def list(self, limit: int = 100) -> list[OrderModel]:
        """List all orders from DynamoDB."""
        try:
            response = self._table.scan(
                Limit=limit,
                FilterExpression=Key("sk").eq("METADATA"),
            )
            entities = [OrderEntity(**item)
                        for item in response.get("Items", [])]
            return [self._to_domain(entity) for entity in entities]

        except ClientError as exc:
            raise RepositoryError(
                operation="list_orders",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def update(self, order: OrderModel) -> OrderModel:
        """Update order in DynamoDB."""
        try:
            self.get_by_id(order.order_id)

            entity = self._to_entity(order)
            item = entity.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="update_order",
                reason=exc.response["Error"]["Code"],
            ) from exc
