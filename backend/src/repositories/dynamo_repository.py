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
from src.infrastructure.persistence import OrderEntity, OrderMapper
from src.repositories.order_repository import IOrderRepository

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import Table

logger = logging.getLogger(__name__)


class DynamoDBOrderRepository(IOrderRepository):
    """DynamoDB persistence with domain/persistence separation."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._table = self._get_table()
        self._mapper = OrderMapper()

    def _get_table(self) -> Table:
        """Initialize DynamoDB table connection."""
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

    def create(self, order: OrderModel) -> OrderModel:
        """Persist order using mapper."""
        try:
            entity = self._mapper.to_entity(order)
            item = entity.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order
        except ClientError as exc:
            raise RepositoryError(
                operation="create_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def get_by_id(self, order_id: str) -> OrderModel:
        """Retrieve order using mapper."""
        try:
            response = self._table.get_item(
                Key={"pk": f"ORDER#{order_id}", "sk": "METADATA"})

            if "Item" not in response:
                raise OrderNotFoundError(order_id)

            entity = OrderEntity(**response["Item"])
            return self._mapper.to_domain(entity)

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="get_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def list(self, limit: int = 100) -> list[OrderModel]:
        """List orders using mapper."""
        try:
            response = self._table.scan(
                Limit=limit,
                FilterExpression=Key("sk").eq("METADATA"),
            )
            entities = [OrderEntity(**item)
                        for item in response.get("Items", [])]
            return [self._mapper.to_domain(entity) for entity in entities]

        except ClientError as exc:
            raise RepositoryError(
                operation="list_orders",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def update(self, order: OrderModel) -> OrderModel:
        """Update order using mapper."""
        try:
            self.get_by_id(order.order_id)

            entity = self._mapper.to_entity(order)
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
