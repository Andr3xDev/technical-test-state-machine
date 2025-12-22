"""
DynamoDB Repository for Order Management
Handles all database operations for orders using AWS DynamoDB
"""
from typing import TYPE_CHECKING, Any, Protocol

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from src.core.config import Settings
from src.domain import (
    OrderModel,
    OrderNotFoundError,
    RepositoryError,
)

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import DynamoDBServiceResource


class OrderRepository(Protocol):
    """Interface for order repository following dependency inversion principle"""

    def create_order(self, order: OrderModel) -> OrderModel: ...

    def get_order(self, order_id: str) -> OrderModel: ...

    def list_orders(
        self, limit: int = 50, last_evaluated_key: dict[str, Any] | None = None
    ) -> dict[str, Any]: ...


class DynamoDBRepository:
    """Repository for managing orders in DynamoDB"""

    def __init__(self, settings: Settings) -> None:
        """
        Initialize DynamoDB client and table reference

        Args:
            settings: Application settings (injected dependency)
        """
        self.settings = settings
        self.dynamodb = self._create_dynamodb_resource()
        self.table = self.dynamodb.Table(settings.TABLE_NAME)
        self.table_name = settings.TABLE_NAME

    def _create_dynamodb_resource(self) -> "DynamoDBServiceResource":
        """Create and configure DynamoDB resource for AWS Cloud"""
        dynamodb_config: dict[str, Any] = {
            "region_name": self.settings.AWS_REGION,
        }

        return boto3.resource("dynamodb", **dynamodb_config)

    def create_order(self, order: OrderModel) -> OrderModel:
        """
        Create a new order in DynamoDB

        Args:
            order: OrderModel instance to create

        Returns:
            OrderModel: Created order

        Raises:
            RepositoryError: If DynamoDB operation fails
        """
        try:
            item = order.model_dump(by_alias=True)
            self.table.put_item(Item=item)
            return order
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            raise RepositoryError("create_order", error_code) from e

    def get_order(self, order_id: str) -> OrderModel:
        """
        Retrieve an order by its ID

        Args:
            order_id: The order ID to retrieve

        Returns:
            OrderModel: The found order

        Raises:
            OrderNotFoundError: If order not found
            RepositoryError: If DynamoDB operation fails
        """
        try:
            pk = f"ORDER#{order_id}"
            response = self.table.get_item(Key={"pk": pk, "sk": "METADATA"})

            if "Item" not in response:
                raise OrderNotFoundError(order_id)

            return OrderModel(**response["Item"])
        except OrderNotFoundError:
            raise
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            raise RepositoryError("get_order", error_code) from e

    def list_orders(
        self, limit: int = 50, last_evaluated_key: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        List all orders with pagination

        Args:
            limit: Maximum number of orders to return
            last_evaluated_key: Key to start from for pagination

        Returns:
            dict containing 'items' and optional 'last_evaluated_key'

        Raises:
            RepositoryError: If DynamoDB operation fails
        """
        try:
            scan_kwargs: dict[str, Any] = {
                "Limit": limit,
                "FilterExpression": Key("sk").eq("METADATA"),
            }

            if last_evaluated_key:
                scan_kwargs["ExclusiveStartKey"] = last_evaluated_key

            response = self.table.scan(**scan_kwargs)

            orders = [OrderModel(**item) for item in response.get("Items", [])]

            result: dict[str, Any] = {"items": orders}

            if "LastEvaluatedKey" in response:
                result["last_evaluated_key"] = response["LastEvaluatedKey"]

            return result
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            raise RepositoryError("list_orders", error_code) from e
