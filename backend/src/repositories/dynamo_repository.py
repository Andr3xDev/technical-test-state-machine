"""
DynamoDB Repository for Order Management
Handles all database operations for orders using AWS DynamoDB
"""
from datetime import UTC, datetime
from typing import Any, Protocol

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError
from mypy_boto3_dynamodb.service_resource import DynamoDBServiceResource, Table

from backend.src.core.config import Settings
from backend.src.domain import OrderModel, OrderNotFoundError, OrderStatus, RepositoryError


class OrderRepository(Protocol):
    """Interface for order repository following dependency inversion principle"""

    def create_order(self, order: OrderModel) -> OrderModel: ...

    def get_order(self, order_id: str) -> OrderModel: ...

    def update_order(self, order: OrderModel) -> OrderModel: ...

    def delete_order(self, order_id: str) -> bool: ...

    def list_orders(
        self, limit: int = 50, last_evaluated_key: dict[str, Any] | None = None
    ) -> dict[str, Any]: ...

    def get_orders_by_status(
        self, status: OrderStatus, limit: int = 50
    ) -> list[OrderModel]: ...

    def order_exists(self, order_id: str) -> bool: ...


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

    def _create_dynamodb_resource(self) -> DynamoDBServiceResource:
        """Create and configure DynamoDB resource"""
        dynamodb_config: dict[str, Any] = {
            "region_name": self.settings.AWS_REGION,
        }

        # Use local endpoint if provided (for development)
        if self.settings.DYNAMODB_ENDPOINT:
            dynamodb_config["endpoint_url"] = self.settings.DYNAMODB_ENDPOINT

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

    def update_order(self, order: OrderModel) -> OrderModel:
        """
        Update an existing order

        Args:
            order: OrderModel instance with updated data

        Returns:
            OrderModel: Updated order

        Raises:
            RepositoryError: If DynamoDB operation fails
        """
        try:
            item = order.model_dump(by_alias=True)
            item["updated_at"] = datetime.now(UTC).isoformat()

            self.table.put_item(Item=item)
            return order
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            raise RepositoryError("update_order", error_code) from e

    def delete_order(self, order_id: str) -> bool:
        """
        Delete an order by its ID

        Args:
            order_id: The order ID to delete

        Returns:
            bool: True if deleted successfully

        Raises:
            RepositoryError: If DynamoDB operation fails
        """
        try:
            pk = f"ORDER#{order_id}"
            self.table.delete_item(Key={"pk": pk, "sk": "METADATA"})
            return True
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            raise RepositoryError("delete_order", error_code) from e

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

    def get_orders_by_status(
        self, status: OrderStatus, limit: int = 50
    ) -> list[OrderModel]:
        """
        Get orders filtered by status

        Args:
            status: Order status to filter by
            limit: Maximum number of orders to return

        Returns:
            list[OrderModel]: List of orders with the specified status

        Raises:
            RepositoryError: If DynamoDB operation fails
        """
        try:
            response = self.table.scan(
                FilterExpression="attribute_exists(#status) AND #status = :status AND sk = :sk",
                ExpressionAttributeNames={"#status": "status"},
                ExpressionAttributeValues={
                    ":status": status.value, ":sk": "METADATA"},
                Limit=limit,
            )

            return [OrderModel(**item) for item in response.get("Items", [])]
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            raise RepositoryError("get_orders_by_status", error_code) from e

    def order_exists(self, order_id: str) -> bool:
        """
        Check if an order exists

        Args:
            order_id: The order ID to check

        Returns:
            bool: True if order exists, False otherwise
        """
        try:
            self.get_order(order_id)
            return True
        except OrderNotFoundError:
            return False
