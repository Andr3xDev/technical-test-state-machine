"""DynamoDB implementation of Order Repository."""

import logging
from typing import TYPE_CHECKING, Any

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from src.core.config import Settings
from src.domain.exceptions.order_exceptions import (
    OrderNotFoundError,
    RepositoryError,
)
from src.domain.models.order import OrderModel
from src.repositories.order_repository import IOrderRepository

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import Table

logger = logging.getLogger(__name__)


class DynamoDBOrderRepository(IOrderRepository):
    """DynamoDB implementation of order persistence."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._table = self._get_table()

    def _get_table(self) -> "Table":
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
        try:
            item = order.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order
        except ClientError as exc:
            raise RepositoryError(
                operation="create_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def get_by_id(self, order_id: str) -> OrderModel:
        try:
            response = self._table.get_item(
                Key={"pk": f"ORDER#{order_id}", "sk": "METADATA"}
            )

            if "Item" not in response:
                raise OrderNotFoundError(order_id)

            return OrderModel(**response["Item"])

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="get_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def list(
        self, limit: int = 50, last_evaluated_key: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        try:
            params: dict[str, Any] = {
                "Limit": limit,
                "FilterExpression": Key("sk").eq("METADATA"),
            }

            if last_evaluated_key:
                params["ExclusiveStartKey"] = last_evaluated_key

            response = self._table.scan(**params)
            orders = [OrderModel(**item) for item in response.get("Items", [])]

            result: dict[str, Any] = {"items": orders}
            if "LastEvaluatedKey" in response:
                result["last_evaluated_key"] = response["LastEvaluatedKey"]

            return result

        except ClientError as exc:
            raise RepositoryError(
                operation="list_orders",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def update(self, order: OrderModel) -> OrderModel:
        """Update an existing order in DynamoDB."""
        try:
            # First verify the order exists
            self.get_by_id(order.order_id)

            # Update the order
            item = order.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="update_order",
                reason=exc.response["Error"]["Code"],
            ) from exc
